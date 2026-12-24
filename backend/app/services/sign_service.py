"""Traffic sign recognition.

The pretrained COCO model recognises exactly one sign: "stop sign". Every other
sign needs a model trained on a sign dataset. Add its weights to
CUSTOM_MODEL_PATHS using the class names below and it is picked up automatically.
"""
SIGN_CATALOGUE = {
    "stop sign": "Stop",
    "no entry": "No Entry",
    "speed limit": "Speed Limit",
    "pedestrian crossing": "Pedestrian Crossing",
    "school zone": "School Zone",
    "turn left": "Turn Left",
    "turn right": "Turn Right",
    "warning sign": "Warning Sign",
}
SIGN_CLASSES = set(SIGN_CATALOGUE)


def sign_support(model_classes: set[str]) -> list[dict]:
    lower = {c.lower() for c in model_classes}
    return [{"sign": label, "supported": key in lower} for key, label in SIGN_CATALOGUE.items()]
