"""Traffic light state from the pixels inside a detected box, verified over time.

This is colour analysis (HSV), not a trained classifier. It cannot tell a vehicle
signal from a pedestrian signal, so its output never grants permission to cross.
"""
from collections import deque

import cv2
import numpy as np

STATES = ("red", "yellow", "green")
# OpenCV hue ranges (0-179)
HUES = {"red": [(0, 9), (165, 179)], "yellow": [(15, 34)], "green": [(40, 95)]}
DISCLAIMER = ("Signal colour only. It may belong to vehicles, not pedestrians. "
              "Never cross a road based on this reading.")


def classify_light(image: np.ndarray, box) -> tuple[str, float]:
    """Return (red|yellow|green|unknown, score 0..1)."""
    height, width = image.shape[:2]
    x1, y1 = max(0, int(box[0])), max(0, int(box[1]))
    x2, y2 = min(width, int(round(box[2]))), min(height, int(round(box[3])))
    if x2 - x1 < 6 or y2 - y1 < 10:
        return "unknown", 0.0
    hsv = cv2.cvtColor(image[y1:y2, x1:x2], cv2.COLOR_BGR2HSV)
    hue, sat, val = cv2.split(hsv)
    lit = (sat >= 90) & (val >= 170)
    area = hue.size
    vertical = (y2 - y1) >= 1.6 * (x2 - x1)

    blobs: dict[str, float] = {}
    for state, ranges in HUES.items():
        mask = np.zeros(hue.shape, bool)
        for low, high in ranges:
            mask |= (hue >= low) & (hue <= high)
        count, _, stats, centroids = cv2.connectedComponentsWithStats((mask & lit).astype(np.uint8))
        for index in range(1, count):
            size = stats[index, cv2.CC_STAT_AREA] / area
            if not 0.015 <= size <= 0.35:  # noise, or a painted housing
                continue
            if vertical:  # a lit lamp must sit where that colour lives
                y = centroids[index][1] / hue.shape[0]
                expected = {"red": y < 0.45, "yellow": 0.28 < y < 0.72, "green": y > 0.55}
                if not expected[state]:
                    continue
            blobs[state] = max(blobs.get(state, 0.0), float(size))
    if not blobs:
        return "unknown", 0.0
    best = max(blobs, key=blobs.get)
    share = blobs[best] / sum(blobs.values())
    if share < 0.7:
        return "unknown", round(share, 2)
    return best, round(share * min(1.0, blobs[best] / 0.06), 2)


class TemporalVerifier:
    """A state is verified only after ``required`` consecutive identical readings."""

    def __init__(self, required: int = 3):
        self.required = required
        self.history: deque[str] = deque(maxlen=required)

    def update(self, state: str) -> dict:
        self.history.append(state)
        streak = 0
        for previous in reversed(self.history):
            if previous != state:
                break
            streak += 1
        verified = state in STATES and streak >= self.required
        return {"status": "verified" if verified else "verifying" if state in STATES else "uncertain",
                "consecutive_frames": streak, "required_frames": self.required}
