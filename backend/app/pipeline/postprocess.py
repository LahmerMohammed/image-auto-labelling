from typing import Dict, List, Optional

from app.models import AnnotationRecord, ImageAsset, InferenceResult, PreprocessResult


def _norm_label(label: str) -> str:
    label = (label or "").strip().lower()
    if not label:
        return "unknown"
    # Example normalization rules:
    synonyms = {
        "person": "human",
        "people": "human",
        "man": "human",
        "woman": "human",
    }
    return synonyms.get(label, label)


def postprocess(
    assets: List[ImageAsset],
    pre: List[PreprocessResult],
    inf: List[InferenceResult],
) -> List[AnnotationRecord]:
    assets_by_id: Dict[str, ImageAsset] = {a.image_id: a for a in assets}
    pre_by_id: Dict[str, PreprocessResult] = {p.image_id: p for p in pre}

    records: List[AnnotationRecord] = []
    for r in inf:
        a = assets_by_id.get(r.image_id)
        p = pre_by_id.get(r.image_id)
        if a is None or p is None:
            # Skip inconsistent pipeline results deterministically
            continue

        raw = r.raw_output or {}
        label = _norm_label(str(raw.get("label", "")))

        conf_val: Optional[float]
        conf_raw = raw.get("confidence", None)
        if conf_raw is None:
            conf_val = None
        else:
            try:
                conf_val = float(conf_raw)
            except (TypeError, ValueError):
                conf_val = None

            records.append(
                AnnotationRecord(
                    image_id=a.image_id,
                    filename=a.original_filename,
                    label=label,
                    confidence=conf_val,
                    width=p.width,
                    height=p.height,
                )
            )

    return records
