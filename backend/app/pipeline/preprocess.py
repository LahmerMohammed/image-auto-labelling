from pathlib import Path
from typing import List

from app.models import ImageAsset, PreprocessResult
from app.utils.image_io import load_image, to_rgb, resize_keep_aspect


def preprocess_assets(
    assets: List[ImageAsset],
    work_dir: Path,
    max_side: int = 640,
    output_format: str = "JPEG",
) -> List[PreprocessResult]:
    """
    Deterministic preprocessing:
        - load
        - convert to RGB
        - resize (max_side)
        - save to work_dir/processed/<image_id>.jpg
    """
    processed: List[PreprocessResult] = []
    out_dir = work_dir / "processed"
    out_dir.mkdir(parents=True, exist_ok=True)

    for a in assets:
        img = load_image(a.stored_path)
        img = to_rgb(img)
        img = resize_keep_aspect(img, max_side=max_side)

        out_path = out_dir / f"{a.image_id}.jpg"
        img.save(out_path, format=output_format, quality=95)

        width, height = img.size
        processed.append(
            PreprocessResult(
                image_id=a.image_id,
                processed_path=out_path,
                width=width,
                height=height,
                format=output_format,
            )
        )

    return processed
