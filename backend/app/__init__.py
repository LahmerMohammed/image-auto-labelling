from pathlib import Path
from flask import Flask

from app.api import api_bp
from app.config import default_config


def create_app() -> Flask:
    project_root = Path(__file__).resolve().parents[2]  # backend/
    cfg = default_config(project_root)

    cfg.upload_dir.mkdir(parents=True, exist_ok=True)
    cfg.export_dir.mkdir(parents=True, exist_ok=True)

    app = Flask(__name__)
    app.config["UPLOAD_DIR"] = str(cfg.upload_dir)
    app.config["EXPORT_DIR"] = str(cfg.export_dir)
    app.config["MAX_CONTENT_LENGTH"] = cfg.max_content_length_bytes

    app.register_blueprint(api_bp, url_prefix="/api")
    return app
