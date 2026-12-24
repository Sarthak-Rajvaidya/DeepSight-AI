from dataclasses import dataclass


@dataclass
class RawDetection:
    class_name: str
    confidence: float
    box: tuple[float, float, float, float]  # x1, y1, x2, y2 in image pixels
    source_model: str = "primary"
    track_id: int | None = None


def iou(a, b) -> float:
    x1, y1 = max(a[0], b[0]), max(a[1], b[1])
    x2, y2 = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def merge_detections(detections: list[RawDetection], threshold: float = 0.6) -> list[RawDetection]:
    """Drop same-class duplicates produced by different models."""
    kept: list[RawDetection] = []
    for det in sorted(detections, key=lambda d: d.confidence, reverse=True):
        if not any(k.class_name == det.class_name and iou(k.box, det.box) >= threshold for k in kept):
            kept.append(det)
    return kept
