import cv2
import numpy as np

from app.services.common import normalize_to_uint8


def apply_convolution(image: np.ndarray, kernel_type: str) -> np.ndarray:
    kernels = {
        "average": np.ones((3, 3), dtype=np.float32) / 9.0,
        "sharpen": np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32),
        "edge": np.array([[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]], dtype=np.float32),
    }
    return cv2.filter2D(image, -1, kernels[kernel_type])


def apply_zero_padding(image: np.ndarray, padding_size: int) -> np.ndarray:
    return cv2.copyMakeBorder(image, padding_size, padding_size, padding_size, padding_size, cv2.BORDER_CONSTANT, value=[0, 0, 0])


def apply_frequency_filter(image: np.ndarray, filter_type: str) -> np.ndarray:
    if filter_type == "low":
        return cv2.GaussianBlur(image, (5, 5), 0)
    if filter_type == "high":
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        return cv2.filter2D(image, -1, kernel)
    low_pass = cv2.GaussianBlur(image, (9, 9), 0)
    return cv2.addWeighted(low_pass, 1.0, cv2.subtract(image, low_pass), 1.0, 0)


def fourier_spectrum(image: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    magnitude = 20 * np.log(np.abs(np.fft.fftshift(np.fft.fft2(gray))) + 1)
    return normalize_to_uint8(magnitude)


def reduce_periodic_noise(image: np.ndarray, radius: int = 10, offset: int = 35) -> np.ndarray:
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    transformed = np.fft.fftshift(np.fft.fft2(gray))
    rows, cols = gray.shape
    center_row, center_col = rows // 2, cols // 2
    mask = np.ones((rows, cols), dtype=np.float32)
    reject_points = [
        (center_row, center_col + offset),
        (center_row, center_col - offset),
        (center_row + offset, center_col),
        (center_row - offset, center_col),
    ]
    for point_row, point_col in reject_points:
        cv2.circle(mask, (point_col, point_row), radius, 0, -1)
    restored = np.fft.ifft2(np.fft.ifftshift(transformed * mask))
    return normalize_to_uint8(np.abs(restored))