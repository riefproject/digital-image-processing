import numpy as np


def image_stats(image: np.ndarray) -> dict:
    height, width = image.shape[:2]
    channels = 1 if image.ndim == 2 else image.shape[2]
    return {"width": width, "height": height, "channels": channels}


def preview_matrix(channel: np.ndarray, size: int = 10) -> list[list[int]]:
    return channel[:size, :size].astype(int).tolist()
