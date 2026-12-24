"""Turns analysis results into prioritised sentences and suppresses repeats.

Speech itself is produced in the browser (SpeechSynthesis). ``SpeechBackend`` is
the seam for future server-side audio (e.g. a wearable without a browser).
Only English is implemented; add catalogues to MESSAGES for Hindi and Marathi.
"""
import time
from dataclasses import asdict, dataclass
from typing import Protocol

PRIORITY = {"critical": 0, "high": 1, "medium": 2, "low": 3}
COOLDOWN_SECONDS = {"low": 14.0, "normal": 8.0, "high": 4.0}

MESSAGES = {"en": {
    "approaching": "Warning! A {name} may be approaching {side}.",
    "vehicle_ahead": "Warning! A {name} has been detected ahead{distance}.",
    "vehicle_side": "A {name} is detected {side}.",
    "obstacle_ahead": "Obstacle detected ahead{distance}: {name}.",
    "obstacle_side": "Possible obstacle {side}: {name}.",
    "person_ahead": "A pedestrian is ahead{distance}.",
    "people": "Multiple pedestrians detected {side}.",
    "light_red": "Red traffic light detected. Do not rely on this alone.",
    "light_yellow": "Yellow traffic light detected.",
    "light_green": "Traffic signal appears green. Verify the crossing is safe before proceeding.",
    "light_unknown": "Traffic signal detected, state uncertain.",
    "sign": "A {name} has been detected.",
}}
SIDES = {"left": "on your left", "right": "on your right", "centre": "ahead"}


class SpeechBackend(Protocol):
    def synthesise(self, text: str, language: str) -> bytes: ...


@dataclass
class Alert:
    key: str
    hazard_type: str
    severity: str
    message: str
    confidence: float
    announce: bool = True

    def as_dict(self) -> dict:
        return asdict(self)


def _distance_phrase(obj: dict, speak: bool) -> str:
    distance = obj["distance"]
    if not speak or distance["status"] == "unavailable":
        return ""
    metres = max(1, round(distance["metres"]))
    return f", roughly {metres} metre{'s' if metres != 1 else ''} away"


def build_alerts(objects: list[dict], lights: list[dict], language: str = "en",
                 speak_distance: bool = False) -> list[Alert]:
    text = MESSAGES.get(language, MESSAGES["en"])
    alerts: list[Alert] = []
    people = [o for o in objects if o["category"] == "pedestrian"]
    if len(people) >= 3:
        positions = {p["position"] for p in people}
        side = SIDES[positions.pop()] if len(positions) == 1 else "ahead"
        alerts.append(Alert("people", "pedestrians", "medium", text["people"].format(side=side),
                            max(p["confidence"] for p in people)))
    for obj in objects:
        name, category, position = obj["class_name"], obj["category"], obj["position"]
        fields = {"name": name, "side": SIDES[position], "distance": _distance_phrase(obj, speak_distance)}
        key = None
        if category in ("vehicle", "bicycle") and obj["approaching"]:
            fields["side"] = {"centre": "from ahead", "left": "from your left", "right": "from your right"}[position]
            key, severity = "approaching", "critical"
        elif category in ("vehicle", "bicycle"):
            key, severity = (("vehicle_ahead", "high") if position == "centre"
                             else ("vehicle_side", "medium"))
        elif category == "obstacle":
            key, severity = (("obstacle_ahead", "high") if obj["in_path"]
                             else ("obstacle_side", "low"))
        elif category == "pedestrian" and obj["in_path"] and len(people) < 3:
            key, severity = "person_ahead", "medium"
        elif category == "traffic_sign":
            key, severity = "sign", "medium"
            fields["name"] = name if "sign" in name else f"{name} sign"
        if key:
            alerts.append(Alert(f"{key}:{name}:{position}", category, severity,
                                text[key].format(**fields), obj["confidence"]))
    if lights:
        states = {light["state"] for light in lights}
        statuses = {light["verification"]["status"] for light in lights}
        confidence = max(light["confidence"] for light in lights)
        state = states.pop() if len(states) == 1 else "unknown"
        if state != "unknown" and statuses == {"verified"}:
            alerts.append(Alert(f"light:{state}", "traffic_light",
                                "high" if state == "red" else "medium", text[f"light_{state}"], confidence))
        elif state != "unknown" and statuses == {"single_image"}:
            alerts.append(Alert(f"light:{state}:single", "traffic_light", "medium",
                                f"Possible {state} traffic light, not verified over time.", confidence))
        elif "verifying" not in statuses:
            alerts.append(Alert("light:unknown", "traffic_light", "medium", text["light_unknown"], confidence))
    unique: dict[str, Alert] = {}
    for alert in sorted(alerts, key=lambda a: (PRIORITY[a.severity], -a.confidence)):
        unique.setdefault(alert.key, alert)
    return list(unique.values())


class DuplicateSuppressor:
    def __init__(self):
        self.last: dict[str, float] = {}

    def apply(self, alerts: list[Alert], frequency: str = "normal", now: float | None = None) -> list[Alert]:
        now = time.monotonic() if now is None else now
        base = COOLDOWN_SECONDS.get(frequency, 8.0)
        for alert in alerts:
            cooldown = min(base, 4.0) if alert.severity == "critical" else base
            alert.announce = now - self.last.get(alert.key, -1e9) >= cooldown
            if alert.announce:
                self.last[alert.key] = now
        if len(self.last) > 500:
            self.last = {k: v for k, v in self.last.items() if now - v < 60}
        return alerts
