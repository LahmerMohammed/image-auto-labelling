from pathlib import Path
from typing import Iterable, List, Tuple
from werkzeug.datastructures import FileStorage

from app.models import ImageAsset
from app.utils.ids import new_image_id


ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def _safe_ext(filename: str) -> str:
    lower = filename.lower()
    ext = Path(lower).suffix
    return ext if ext in ALLOWED_EXTENSIONS else ""


def save_uploads(files: Iterable[FileStorage], upload_dir: Path) -> Tuple[List[ImageAsset], List[str]]:
    assets: List[ImageAsset] = []
    errors: List[str] = []

    upload_dir.mkdir(parents=True, exist_ok=True)

    for f in files:
        if not f or not getattr(f, "filename", ""):
            errors.append("Missing filename.")
            continue

        ext = _safe_ext(f.filename)
        if not ext:
            errors.append(f"Unsupported file type: {f.filename}")
            continue

        image_id = new_image_id()
        stored_path = upload_dir / f"{image_id}{ext}"
        f.save(stored_path)

        assets.append(
            ImageAsset(
                image_id=image_id,
                original_filename=f.filename,
                stored_path=stored_path,
            )
        )

    return assets, errors
