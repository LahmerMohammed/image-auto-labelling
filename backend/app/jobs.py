import datetime
import json
import logging
import queue
import threading
import urllib.request
import uuid
from pathlib import Path
from typing import Dict, Iterable, Tuple

from app.models import AnnotationRecord, ImageAsset, Job
from app.pipeline.export import export_csv
from app.pipeline.inference import InferenceClient, run_inference
from app.pipeline.postprocess import postprocess
from app.pipeline.preprocess import preprocess_assets
from app.storage import save_uploads


logger = logging.getLogger(__name__)


class JobManager:
    """
    Simple in-memory job manager with a background worker thread.
    Designed for clarity over durability.
    """

    def __init__(self, upload_root: Path, export_root: Path):
        self.upload_root = upload_root
        self.export_root = export_root
        self.jobs: Dict[str, Job] = {}
        self.lock = threading.Lock()
        self.queue: "queue.Queue[str]" = queue.Queue()

        self.worker = threading.Thread(target=self._worker_loop, daemon=True)
        self.worker.start()

    def create_job_with_uploads(self, files: Iterable, callback_url: str | None) -> Job:
        job_id = uuid.uuid4().hex
        work_dir = self.upload_root / job_id
        work_dir.mkdir(parents=True, exist_ok=True)

        assets, errors = save_uploads(files, upload_dir=work_dir)
        if not assets:
            raise ValueError("No valid images uploaded.")

        job = Job(
            job_id=job_id,
            status="created",
            callback_url=callback_url,
            created_at=datetime.datetime.utcnow(),
            completed_at=None,
            error=None,
            work_dir=work_dir,
            assets=assets,
            errors=errors,
        )

        with self.lock:
            self.jobs[job_id] = job

        return job

    def add_images(self, job_id: str, files: Iterable) -> Tuple[int, list[str]]:
        job = self._get_job(job_id)
        if job.status in {"running", "completed", "failed", "canceled"}:
            raise ValueError("Cannot upload images when job is running or finished.")
        assets, errors = save_uploads(files, upload_dir=job.work_dir)

        with self.lock:
            job.assets.extend(assets)
            job.errors.extend(errors)

        return len(assets), errors

    def cancel_job(self, job_id: str) -> Job:
        job = self._get_job(job_id)
        with self.lock:
            if job.status in {"completed", "failed", "canceled"}:
                raise ValueError("Job already finished.")
            if job.status == "running":
                raise ValueError("Cannot cancel a running job.")
            job.status = "canceled"
            job.completed_at = datetime.datetime.utcnow()
            job.error = "Canceled by user."
        return job

    def queue_job(self, job_id: str) -> Job:
        job = self._get_job(job_id)
        with self.lock:
            if job.status in {"running"}:
                raise ValueError("Job already running.")
            if job.status in {"queued"}:
                return job
            if job.status in {"completed", "failed", "canceled"}:
                raise ValueError("Job already finished.")
            job.status = "queued"
            job.error = None
        self.queue.put(job_id)
        return job

    def get_job(self, job_id: str) -> Job:
        return self._get_job(job_id)

    def _get_job(self, job_id: str) -> Job:
        with self.lock:
            job = self.jobs.get(job_id)
        if job is None:
            raise KeyError("Job not found.")
        return job

    def _worker_loop(self) -> None:
        while True:
            job_id = self.queue.get()
            try:
                self._run_job(job_id)
            except Exception:
                logger.exception("Unexpected worker error for job_id=%s", job_id)
            finally:
                self.queue.task_done()

    def _run_job(self, job_id: str) -> None:
        job = self._get_job(job_id)
        if job.status == "canceled":
            return
        with self.lock:
            job.status = "running"
            job.error = None

        try:
            self._execute_pipeline(job)
            with self.lock:
                job.status = "completed"
                job.completed_at = datetime.datetime.utcnow()
        except Exception as exc:
            with self.lock:
                job.status = "failed"
                job.completed_at = datetime.datetime.utcnow()
                job.error = str(exc)
            logger.exception("Job failed job_id=%s", job_id)
        finally:
            if job.callback_url:
                snapshot = self._snapshot(job)
                threading.Thread(
                    target=self._send_webhook, args=(snapshot,), daemon=True
                ).start()

    def _execute_pipeline(self, job: Job) -> None:
        if not job.assets:
            raise ValueError("No images uploaded for this job.")

        pre = preprocess_assets(job.assets, work_dir=job.work_dir, max_side=640)
        client = InferenceClient()
        inf = run_inference(client, pre)
        records: list[AnnotationRecord] = postprocess(job.assets, pre, inf)

        export_path = self.export_root / f"{job.job_id}.csv"
        export_csv(records, export_path)

        with self.lock:
            job.export_path = export_path

    def _snapshot(self, job: Job) -> Job:
        with self.lock:
            return Job(
                job_id=job.job_id,
                status=job.status,
                callback_url=job.callback_url,
                created_at=job.created_at,
                completed_at=job.completed_at,
                error=job.error,
                work_dir=job.work_dir,
                export_path=job.export_path,
                assets=job.assets.copy(),
                errors=job.errors.copy(),
            )

    def _send_webhook(self, job: Job) -> None:
        payload = {
            "job_id": job.job_id,
            "status": job.status,
            "result_url": f"/api/jobs/{job.job_id}/results",
            "error": job.error,
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            job.callback_url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                resp.read()
        except Exception:
            logger.warning("Failed to deliver webhook for job_id=%s", job.job_id)
