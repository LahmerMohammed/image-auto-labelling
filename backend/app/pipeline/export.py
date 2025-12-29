import csv
from pathlib import Path
from typing import List

from app.models import AnnotationRecord


CSV_FIELDS = ["image_id", "filename", "label", "confidence", "width", "height"]


def export_csv(records: List[AnnotationRecord], export_path: Path) -> Path:
    export_path.parent.mkdir(parents=True, exist_ok=True)

    with export_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        for r in records:
            w.writerow(
                {
                    "image_id": r.image_id,
                    "filename": r.filename,
                    "label": r.label,
                    "confidence": r.confidence if r.confidence is not None else "",
                    "width": r.width,
                    "height": r.height,
                }
            )

    return export_path
