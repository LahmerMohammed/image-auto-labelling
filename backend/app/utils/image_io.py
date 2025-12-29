from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image


def load_image(path: Path) -> Image.Image:
    return Image.open(path)


def save_image(img: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path)


def to_rgb(img: Image.Image) -> Image.Image:
    if img.mode != "RGB":
        return img.convert("RGB")
    return img


def resize_keep_aspect(img: Image.Image, max_side: int) -> Image.Image:
    w, h = img.size
    if max(w, h) <= max_side:
        return img

    scale = max_side / float(max(w, h))
    new_w = max(1, int(round(w * scale)))
    new_h = max(1, int(round(h * scale)))
    return img.resize((new_w, new_h), Image.BILINEAR)


def normalize_to_float01(img: Image.Image) -> np.ndarray:
    arr = np.asarray(img).astype(np.float32)
    return arr / 255.0


def image_meta(img: Image.Image) -> Tuple[int, int, str]:
    w, h = img.size
    fmt = (img.format or "UNKNOWN").upper()
    return w, h, fmt
