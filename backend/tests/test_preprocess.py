from pathlib import Path

from app.models import ImageAsset
from app.pipeline.preprocess import preprocess_assets


def test_preprocess_assets_resizes_and_saves(tmp_path: Path):
    # Arrange: create a fake upload
    upload_dir = tmp_path / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)

    source_img = Path(__file__).resolve().parents[1] / "person.jpeg"
    stored_path = upload_dir / "img1.jpeg"
    stored_path.write_bytes(source_img.read_bytes())

    assets = [
        ImageAsset(
            image_id="img1",
            original_filename="img1.png",
            stored_path=stored_path,
        )
    ]

    # Act: preprocess (max_side=640)
    work_dir = tmp_path / "work"
    results = preprocess_assets(assets, work_dir=work_dir, max_side=640)

    # Assert: one result, resized dimensions obey max_side, file exists
    assert len(results) == 1
    res = results[0]
    assert res.image_id == "img1"
    assert res.processed_path.exists()
    assert max(res.width, res.height) <= 640

    # Ensure format persisted
    assert res.format == "JPEG"
