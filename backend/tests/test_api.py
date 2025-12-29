import io
from pathlib import Path

import pytest

from app import create_app
from app import api as api_module


@pytest.fixture()
def client(tmp_path, monkeypatch):
    app = create_app()
    # Point uploads/exports to a temp dir for isolation.
    upload_dir = tmp_path / "uploads"
    export_dir = tmp_path / "exports"
    upload_dir.mkdir(parents=True, exist_ok=True)
    export_dir.mkdir(parents=True, exist_ok=True)
    app.config["UPLOAD_DIR"] = str(upload_dir)
    app.config["EXPORT_DIR"] = str(export_dir)

    # Reset the JobManager singleton so it uses the temp dirs.
    api_module._job_manager = None

    with app.test_client() as client:
        yield client


def _person_image_bytes() -> bytes:
    person_img = Path(__file__).resolve().parents[1] / "person.jpeg"
    return person_img.read_bytes()


def test_create_job_requires_files(client):
    resp = client.post("/api/jobs")
    assert resp.status_code == 400
    assert "Missing 'files' field." in resp.get_json().get("error", "")


def test_status_not_found(client):
    resp = client.get("/api/jobs/bad-id")
    assert resp.status_code == 404
    assert "Job not found." in resp.get_json().get("error", "")


def test_create_and_cancel_job(client):
    image_bytes = _person_image_bytes()
    data = {"files": (io.BytesIO(image_bytes), "person.jpg")}

    create_resp = client.post("/api/jobs", data=data, content_type="multipart/form-data")
    assert create_resp.status_code == 201
    body = create_resp.get_json()
    job_id = body["job_id"]
    assert body["status"] == "created"
    assert body["uploaded"] == 1

    # Status should reflect the created job
    status_resp = client.get(f"/api/jobs/{job_id}")
    assert status_resp.status_code == 200
    assert status_resp.get_json()["status"] == "created"

    # Cancel before running
    cancel_resp = client.post(f"/api/jobs/{job_id}/cancel")
    cancel_body = cancel_resp.get_json()
    assert cancel_resp.status_code == 200
    assert cancel_body["status"] == "canceled"
    assert "Canceled by user." in cancel_body["error"]

    # Second cancel should fail
    cancel_again = client.post(f"/api/jobs/{job_id}/cancel")
    assert cancel_again.status_code == 400


def test_queue_job_and_cancel_while_queued(client):
    image_bytes = _person_image_bytes()
    data = {"files": (io.BytesIO(image_bytes), "person.jpg")}

    create_resp = client.post("/api/jobs", data=data, content_type="multipart/form-data")
    job_id = create_resp.get_json()["job_id"]

    queue_resp = client.post(f"/api/jobs/{job_id}/run")
    assert queue_resp.status_code == 200
    assert queue_resp.get_json()["status"] == "queued"

    cancel_resp = client.post(f"/api/jobs/{job_id}/cancel")
    cancel_body = cancel_resp.get_json()
    assert cancel_resp.status_code == 200
    assert cancel_body["status"] == "canceled"


def test_queue_requires_existing_job(client):
    resp = client.post("/api/jobs/doesnotexist/run")
    assert resp.status_code == 404
    assert "Job not found." in resp.get_json().get("error", "")
