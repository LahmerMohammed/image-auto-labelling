from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    upload_dir: Path
    export_dir: Path
    max_content_length_bytes: int = 50 * 1024 * 1024  # 50MB


def default_config(project_root: Path) -> Config:
    data_dir = project_root / "data"
    return Config(
        upload_dir=data_dir / "uploads",
        export_dir=data_dir / "exports",
    )
