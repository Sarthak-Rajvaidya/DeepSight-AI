"""Approximate distance from a single camera (pinhole model + assumed object height).

    distance = real_height_m * focal_length_px / box_height_px

This is an estimate with a wide error band, never a measurement. A stereo camera,
depth sensor or LiDAR should implement ``DistanceProvider`` and return
status="measured".
"""
import math
from dataclasses import asdict, dataclass
from typing import Protocol

from app.core.config import get_config

# class: (typical height in metres, relative spread of that height)
TYPICAL_HEIGHTS = {
    "person": (1.65, 0.12), "car": (1.5, 0.15), "bus": (3.1, 0.12), "truck": (3.0, 0.30),
    "motorcycle": (1.15, 0.20), "bicycle": (1.05, 0.20), "chair": (0.9, 0.20),
    "bench": (0.85, 0.20), "fire hydrant": (0.75, 0.20),
}


@dataclass
class DistanceEstimate:
    status: str  # measured | estimated | unavailable
    metres: float | None = None
    min_metres: float | None = None
    max_metres: float | None = None
    confidence: str | None = None  # low | medium
    method: str | None = None
    reason: str | None = None

    def as_dict(self) -> dict:
        return asdict(self)


class DistanceProvider(Protocol):
    def estimate(self, class_name: str, box, width: int, height: int) -> DistanceEstimate: ...


def unavailable(reason: str) -> DistanceEstimate:
    return DistanceEstimate(status="unavailable", reason=reason)


class PinholeDistanceProvider:
    def focal_length(self, width: int) -> tuple[float, bool]:
        config = get_config()
        if config.camera_focal_length_px and config.camera_calibration_width:
            return config.camera_focal_length_px * width / config.camera_calibration_width, True
        return width / (2 * math.tan(math.radians(config.camera_horizontal_fov_deg) / 2)), False

    def estimate(self, class_name: str, box, width: int, height: int) -> DistanceEstimate:
        if class_name not in TYPICAL_HEIGHTS:
            return unavailable("no reference size for this class")
        if box[1] <= 2 or box[3] >= height - 2:
            return unavailable("object is cut off by the frame edge")
        box_height = box[3] - box[1]
        if box_height < 24:
            return unavailable("object is too small in the image")
        real_height, spread = TYPICAL_HEIGHTS[class_name]
        focal, calibrated = self.focal_length(width)
        metres = real_height * focal / box_height
        if metres > get_config().max_distance_estimate_m:
            return unavailable("beyond the range this method is allowed to report")
        uncertainty = math.sqrt(spread**2 + (0.05 if calibrated else 0.25) ** 2 + 0.08**2)
        return DistanceEstimate(
            status="estimated",
            metres=round(metres, 1),
            min_metres=round(metres * (1 - uncertainty), 1),
            max_metres=round(metres * (1 + uncertainty), 1),
            confidence="medium" if calibrated and spread <= 0.15 else "low",
            method="pinhole, calibrated camera" if calibrated else "pinhole, assumed field of view",
        )


distance_provider: DistanceProvider = PinholeDistanceProvider()
