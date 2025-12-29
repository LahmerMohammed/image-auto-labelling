from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class ImageAsset:
    image_id: str
    original_filename: str
    stored_path: Path


@dataclass(frozen=True)
class PreprocessResult:
    image_id: str
    processed_path: Path
    width: int
    height: int
    format: str


@dataclass(frozen=True)
class InferenceResult:
    image_id: str
    raw_output: Dict[str, Any]  # model-dependent


@dataclass(frozen=True)
class AnnotationRecord:
    image_id: str
    filename: str
    label: str
    confidence: Optional[float]
    width: int
    height: int
