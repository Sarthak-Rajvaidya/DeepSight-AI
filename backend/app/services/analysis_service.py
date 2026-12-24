"""The pipeline: detect -> track -> classify -> position/distance -> prioritise."""
import time

import numpy as np

from app.services import traffic_service
from app.services.audio_service import build_alerts
from app.services.detection_service import categorise, detector
from app.services.distance_service import distance_provider
from app.services.obstacle_service import in_immediate_path, relative_position
from app.services.session_service import StreamSession


def analyse(image: np.ndarray, settings: dict, session: StreamSession | None = None) -> dict:
    started = time.perf_counter()
    height, width = image.shape[:2]
    detections = detector.detect(image, settings["confidence_threshold"])
    mirrored = settings["mirror_positions"]
    objects, lights = [], []
    seen_lights: dict[str, traffic_service.TemporalVerifier] = {}
    if session:
        session.tracker.update(detections)
    for det in sorted(detections, key=lambda d: d.confidence, reverse=True):
        category = categorise(det.class_name)
        obj = {
            "class_name": det.class_name, "category": category,
            "confidence": round(det.confidence, 3),
            "box": [round(v, 1) for v in det.box], "track_id": det.track_id,
            "position": relative_position(det.box, width, mirrored),
            "in_path": in_immediate_path(det.box, width, height),
            "approaching": bool(session and category in ("vehicle", "bicycle")
                                and session.tracker.is_approaching(det)),
            "distance": distance_provider.estimate(det.class_name, det.box, width, height).as_dict(),
        }
        objects.append(obj)
        if category == "traffic_light":
            state, score = traffic_service.classify_light(image, det.box)
            if session:
                key = str(det.track_id) if det.track_id is not None else f"untracked-{obj['position']}"
                verifier = session.lights.get(key) or traffic_service.TemporalVerifier()
                seen_lights[key] = verifier
                verification = verifier.update(state)
            else:
                verification = {"status": "single_image", "consecutive_frames": 1, "required_frames": 3}
            lights.append({"state": state, "state_score": score, "confidence": obj["confidence"],
                           "box": obj["box"], "position": obj["position"], "verification": verification})
    if session:
        session.lights = seen_lights  # a light that vanishes must be verified again
    alerts = build_alerts(objects, lights, settings["language"], settings["speak_distance"])
    if session:
        session.suppressor.apply(alerts, settings["alert_frequency"])
    return {
        "image": {"width": width, "height": height},
        "detections": objects,
        "traffic_lights": lights,
        "alerts": [a.as_dict() for a in alerts],
        "processing_ms": round((time.perf_counter() - started) * 1000, 1),
    }
