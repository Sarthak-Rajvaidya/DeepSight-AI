"""Relative position and path analysis.

COCO-pretrained YOLO only knows the classes below. It cannot see stones, loose
boxes, potholes, kerbs or stairs. A model trained for those can be added with
CUSTOM_MODEL_PATHS; map its class names into OBSTACLE_CLASSES.
"""
OBSTACLE_CLASSES = {
    "backpack", "handbag", "suitcase", "chair", "couch", "bench", "potted plant",
    "dining table", "bed", "toilet", "fire hydrant", "parking meter", "dog", "cow",
    "horse", "sheep", "elephant", "bear", "refrigerator", "tv",
    # reserved for future custom models
    "stone", "box", "pothole", "stairs", "debris", "pole", "barrier",
}


def relative_position(box, width: int, mirrored: bool = False) -> str:
    """left / centre / right from the user's point of view (forward-facing camera)."""
    centre = (box[0] + box[2]) / 2 / width
    if mirrored:
        centre = 1 - centre
    if centre < 0.35:
        return "left"
    if centre > 0.65:
        return "right"
    return "centre"


def in_immediate_path(box, width: int, height: int) -> bool:
    """Heuristic: overlaps the middle corridor and reaches the lower part of the frame."""
    overlap = max(0.0, min(box[2], 0.7 * width) - max(box[0], 0.3 * width))
    narrowest = min(box[2] - box[0], 0.4 * width)
    return narrowest > 0 and overlap / narrowest >= 0.5 and box[3] >= 0.65 * height
