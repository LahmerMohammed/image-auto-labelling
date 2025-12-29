from pathlib import Path
from typing import List

from flask import Blueprint, current_app, jsonify, request

from app.models import AnnotationRecord
from app.storage import save_uploads
from app.pipeline.preprocess import preprocess_assets
from app.pipeline.inference import InferenceClient, run_inference
from app.pipeline.postprocess import postprocess
from app.pipeline.export import export_csv


api_bp = Blueprint("api", __name__)


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok"})


@api_bp.post("/label")
def label_images():
    """
    Multipart form:
        - files: multiple image files
    Response:
        - json summary + path to exported csv filename (relative)
    """
    if "files" not in request.files:
        return jsonify({"error": "Missing 'files' field."}), 400

    files = request.files.getlist("files")
    upload_dir = Path(current_app.config["UPLOAD_DIR"])
    export_dir = Path(current_app.config["EXPORT_DIR"])

    assets, errors = save_uploads(files, upload_dir=upload_dir)
    if not assets:
        return jsonify({"error": "No valid images uploaded.", "details": errors}), 400

    # Work dir per request could be improved later (job id); keep deterministic/simple for now:
    work_dir = upload_dir

    pre = preprocess_assets(assets, work_dir=work_dir, max_side=640)
    client = InferenceClient()
    inf = run_inference(client, pre)
    records: List[AnnotationRecord] = postprocess(assets, pre, inf)

    csv_path = export_dir / "annotations.csv"
    export_csv(records, csv_path)

    return jsonify(
        {
            "uploaded": len(assets),
            "skipped": len(errors),
            "errors": errors,
            "annotations": len(records),
            "csv": str(csv_path.name),
        }
    )
