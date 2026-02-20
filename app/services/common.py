from __future__ import annotations

import base64
from pathlib import Path
from uuid import uuid4

import cv2
import numpy as np
from fastapi import UploadFile

from app.core.paths import STATIC_DIR


async def read_upload_image(file: UploadFile, flags: int = cv2.IMREAD_COLOR) -> np.ndarray | None:
    data = await file.read()
    if not data:
        return None
    return cv2.imdecode(np.frombuffer(data, np.uint8), flags)


def decode_data_url_to_image(data_url: str) -> np.ndarray | None:
    if not data_url or "," not in data_url:
        return None
    _, encoded = data_url.split(",", 1)
    binary = base64.b64decode(encoded)
    return cv2.imdecode(np.frombuffer(binary, np.uint8), cv2.IMREAD_COLOR)


def save_image(image: np.ndarray, folder, prefix: str) -> str:
    filename = f"{prefix}_{uuid4().hex}.png"
    output_path = folder / filename
    cv2.imwrite(str(output_path), image)
    return f"/static/{output_path.relative_to(STATIC_DIR).as_posix()}"


def load_cached_image(filename: str, folder, flags: int = cv2.IMREAD_COLOR) -> tuple[np.ndarray | None, str, str]:
    if not filename:
        return None, "", ""
    safe_name = Path(filename).name
    image_path = (folder / safe_name).resolve()
    try:
        image_path.relative_to(folder.resolve())
    except ValueError:
        return None, "", ""
    image = cv2.imread(str(image_path), flags)
    if image is None:
        return None, "", ""
    return image, f"/static/{image_path.relative_to(STATIC_DIR).as_posix()}", safe_name


async def resolve_upload_or_cached_image(
    file: UploadFile | None,
    cached_image_name: str,
    folder,
    prefix: str,
    flags: int = cv2.IMREAD_COLOR,
) -> tuple[np.ndarray | None, str, str]:
    if file is not None and file.filename:
        image = await read_upload_image(file, flags)
        if image is None:
            return None, "", ""
        saved_path = save_image(image, folder, prefix)
        return image, saved_path, Path(saved_path).name
    return load_cached_image(cached_image_name, folder, flags)


def normalize_to_uint8(image: np.ndarray) -> np.ndarray:
    return cv2.normalize(image, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
