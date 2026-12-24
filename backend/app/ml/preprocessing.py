import cv2
import numpy as np


def prepare_for_ocr(image: np.ndarray) -> tuple[np.ndarray, float]:
    """Grayscale, resize and local contrast enhancement. Returns (image, scale)."""
    height, width = image.shape[:2]
    longest = max(height, width)
    scale = 1.0
    if longest > 1600:
        scale = 1600 / longest
    elif longest < 800:
        scale = min(2.0, 800 / longest)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if scale != 1.0:
        gray = cv2.resize(gray, None, fx=scale, fy=scale,
                          interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
    return cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray), scale
