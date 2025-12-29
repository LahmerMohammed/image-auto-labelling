import csv
from pathlib import Path

from flask import Blueprint, current_app, jsonify, request, send_file

from app.jobs import JobManager


api_bp = Blueprint("api", __name__)
_job_manager: JobManager | None = None


def _manager() -> JobManager:
    global _job_manager
    if _job_manager is None:
        upload_dir = Path(current_app.config["UPLOAD_DIR"])
        export_dir = Path(current_app.config["EXPORT_DIR"])
        _job_manager = JobManager(upload_dir, export_dir)
    return _job_manager


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok"})


@api_bp.post("/jobs")
def create_job():
    """
    Create a new labeling job by uploading images (multipart/form-data).
    Optional form field: callback_url
    """
    if "files" not in request.files:
        return jsonify({"error": "Missing 'files' field."}), 400

    callback_url = request.form.get("callback_url")
    manager = _manager()
    try:
        job = manager.create_job_with_uploads(request.files.getlist("files"), callback_url=callback_url)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"job_id": job.job_id, "status": job.status, "uploaded": len(job.assets), "errors": job.errors}), 201


@api_bp.post("/jobs/<job_id>/run")
def run_job(job_id: str):
    manager = _manager()
    try:
        job = manager.queue_job(job_id)
    except KeyError:
        return jsonify({"error": "Job not found."}), 404
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"job_id": job.job_id, "status": "queued"})


@api_bp.post("/jobs/<job_id>/cancel")
def cancel_job(job_id: str):
    manager = _manager()
    try:
        job = manager.cancel_job(job_id)
    except KeyError:
        return jsonify({"error": "Job not found."}), 404
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    return jsonify({"job_id": job.job_id, "status": job.status, "error": job.error})


@api_bp.get("/jobs/<job_id>")
def get_job(job_id: str):
    manager = _manager()
    try:
        job = manager.get_job(job_id)
    except KeyError:
        return jsonify({"error": "Job not found."}), 404

    if job.status == "completed":
        if job.export_path and job.export_path.exists():
            return send_file(job.export_path, mimetype="text/csv", as_attachment=True)
        return jsonify({"error": "Results not available."}), 404

    payload = {"job_id": job.job_id, "status": job.status}
    if job.status in {"failed", "canceled"}:
        payload["error"] = job.error
    return jsonify(payload)
