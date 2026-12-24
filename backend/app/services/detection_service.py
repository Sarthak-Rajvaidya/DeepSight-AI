"""Object detection. Replace ``Detector`` to swap or fine-tune the model."""
from typing import Protocol

import numpy as np

from app.ml.inference import run_yolo
from app.ml.postprocessing import RawDetection

VEHICLES = {"car", "bus", "truck", "motorcycle", "train"}
PEDESTRIANS = {"person"}
CYCLES = {"bicycle"}


class Detector(Protocol):
    def detect(self, image: np.ndarray, confidence: float) -> list[RawDetection]: ...


class YoloDetector:
    def detect(self, image: np.ndarray, confidence: float) -> list[RawDetection]:
        return run_yolo(image, confidence)


def categorise(class_name: str) -> str:
    from app.services.obstacle_service import OBSTACLE_CLASSES
    from app.services.sign_service import SIGN_CLASSES

    name = class_name.lower()
    if name in VEHICLES:
        return "vehicle"
    if name in PEDESTRIANS:
        return "pedestrian"
    if name in CYCLES:
        return "bicycle"
    if name == "traffic light":
        return "traffic_light"
    if name in SIGN_CLASSES:
        return "traffic_sign"
    if name in OBSTACLE_CLASSES:
        return "obstacle"
    return "other"


detector: Detector = YoloDetector()
