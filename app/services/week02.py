import cv2
import numpy as np

from app.core.paths import HISTOGRAM_DIR
from app.services.common import save_image


def generate_histogram_canvas(histograms: list[np.ndarray], colors: list[tuple[int, int, int]], labels: list[str]) -> np.ndarray:
    width, height = 900, 420
    canvas = np.full((height, width, 3), 250, dtype=np.uint8)
    chart_left, chart_right = 70, width - 30
    chart_top, chart_bottom = 30, height - 60
    cv2.rectangle(canvas, (chart_left, chart_top), (chart_right, chart_bottom), (220, 223, 228), 1)
    for tick in range(0, 257, 64):
        x = chart_left + int((chart_right - chart_left) * tick / 255)
        cv2.line(canvas, (x, chart_top), (x, chart_bottom), (235, 237, 240), 1)
        cv2.putText(canvas, str(tick), (x - 10, chart_bottom + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (70, 70, 70), 1)
    max_value = max(float(hist.max()) for hist in histograms) or 1.0
    for index, hist in enumerate(histograms):
        points = []
        for value_index in range(256):
            px = chart_left + int((chart_right - chart_left) * value_index / 255)
            py = chart_bottom - int((chart_bottom - chart_top) * float(hist[value_index]) / max_value)
            points.append([px, py])
        polyline = np.array(points, dtype=np.int32).reshape((-1, 1, 2))
        cv2.polylines(canvas, [polyline], False, colors[index], 2)
        cv2.putText(canvas, labels[index], (chart_left + 20 + index * 140, chart_top + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, colors[index], 2)
    return canvas


def save_histogram_image(image: np.ndarray, color_mode: str) -> str:
    if color_mode == "gray":
        gray = image if image.ndim == 2 else cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256]).flatten()
        canvas = generate_histogram_canvas([hist], [(75, 85, 99)], ["Grayscale"])
        return save_image(canvas, HISTOGRAM_DIR, "hist_gray")
    histograms = [
        cv2.calcHist([image], [0], None, [256], [0, 256]).flatten(),
        cv2.calcHist([image], [1], None, [256], [0, 256]).flatten(),
        cv2.calcHist([image], [2], None, [256], [0, 256]).flatten(),
    ]
    canvas = generate_histogram_canvas(histograms, [(239, 68, 68), (34, 197, 94), (59, 130, 246)], ["Red", "Green", "Blue"])
    return save_image(canvas, HISTOGRAM_DIR, "hist_color")


def match_histogram_channel(source: np.ndarray, reference: np.ndarray) -> np.ndarray:
    src_hist = np.bincount(source.ravel(), minlength=256).astype(np.float64)
    ref_hist = np.bincount(reference.ravel(), minlength=256).astype(np.float64)
    src_cdf = np.cumsum(src_hist) / source.size
    ref_cdf = np.cumsum(ref_hist) / reference.size
    mapping = np.zeros(256, dtype=np.uint8)
    ref_index = 0
    for src_index in range(256):
        while ref_index < 255 and ref_cdf[ref_index] < src_cdf[src_index]:
            ref_index += 1
        mapping[src_index] = ref_index
    return mapping[source]


def match_histogram_color(source: np.ndarray, reference: np.ndarray) -> np.ndarray:
    return np.stack([match_histogram_channel(source[:, :, idx], reference[:, :, idx]) for idx in range(3)], axis=-1)