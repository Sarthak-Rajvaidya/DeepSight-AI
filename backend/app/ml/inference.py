import numpy as np

from app.core.config import get_config
from app.ml.model_loader import ModelUnavailableError, registry
from app.ml.postprocessing import RawDetection, merge_detections


def run_yolo(image: np.ndarray, confidence: float) -> list[RawDetection]:
    if not registry.primary_ready:
        raise ModelUnavailableError("Object detection model is not loaded")
    detections: list[RawDetection] = []
    for loaded in registry.models:
        if loaded.model is None:
            continue
        with loaded.lock:
            result = loaded.model.predict(image, conf=confidence, imgsz=get_config().inference_image_size,
                                          device=loaded.device, verbose=False)[0]
        for box in result.boxes:
            detections.append(RawDetection(
                class_name=result.names[int(box.cls)],
                confidence=float(box.conf),
                box=tuple(float(v) for v in box.xyxy[0]),
                source_model=loaded.role,
            ))
    return merge_detections(detections)
