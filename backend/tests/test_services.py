import cv2
import numpy as np
import pytest

from app.services.audio_service import MESSAGES, DuplicateSuppressor, build_alerts
from app.services.distance_service import PinholeDistanceProvider
from app.services.obstacle_service import in_immediate_path, relative_position
from app.services.ocr_service import is_new_text, reading_order
from app.services.traffic_service import TemporalVerifier, classify_light


def lamp(colour_bgr, centre_y, housing=(20, 20, 20)):
    image = np.full((150, 60, 3), housing, np.uint8)
    cv2.circle(image, (30, centre_y), 16, colour_bgr, -1)
    return image


@pytest.mark.parametrize("colour,y,state", [((0, 0, 255), 27, "red"), ((0, 200, 255), 75, "yellow"),
                                            ((100, 230, 0), 123, "green")])
def test_light_colours(colour, y, state):
    assert classify_light(lamp(colour, y), (0, 0, 60, 150))[0] == state


def test_light_uncertain_cases():
    assert classify_light(np.full((150, 60, 3), 20, np.uint8), (0, 0, 60, 150))[0] == "unknown"
    assert classify_light(lamp((0, 0, 255), 123), (0, 0, 60, 150))[0] == "unknown"  # red in green slot
    yellow_housing = lamp((20, 20, 20), 75, housing=(0, 200, 255))
    assert classify_light(yellow_housing, (0, 0, 60, 150))[0] == "unknown"
    both = lamp((0, 0, 255), 27)
    cv2.circle(both, (30, 123), 16, (100, 230, 0), -1)
    assert classify_light(both, (0, 0, 60, 150))[0] == "unknown"


def test_temporal_verification_resets_on_change():
    verifier = TemporalVerifier(3)
    assert [verifier.update(s)["status"] for s in ("red", "red", "red", "green", "unknown")] == \
        ["verifying", "verifying", "verified", "verifying", "uncertain"]


def test_distance_is_a_range_or_unavailable():
    provider = PinholeDistanceProvider()
    estimate = provider.estimate("person", (100, 100, 160, 300), 640, 480)
    assert estimate.status == "estimated" and estimate.min_metres < estimate.metres < estimate.max_metres
    for name, box in (("person", (100, 0, 160, 300)), ("person", (1, 100, 5, 110)),
                      ("kite", (100, 100, 160, 300)), ("car", (100, 100, 160, 130))):
        result = provider.estimate(name, box, 640, 480)
        assert result.status == "unavailable" and result.metres is None and result.reason


def test_position_and_path():
    assert [relative_position((x, 0, x + 10, 10), 100) for x in (5, 45, 85)] == ["left", "centre", "right"]
    assert relative_position((5, 0, 15, 10), 100, mirrored=True) == "right"
    assert in_immediate_path((40, 50, 60, 90), 100, 100)
    assert not in_immediate_path((0, 50, 15, 90), 100, 100)


def obj(name="car", category="vehicle", position="centre", approaching=False):
    return {"class_name": name, "category": category, "position": position, "approaching": approaching,
            "confidence": 0.9, "in_path": True, "distance": {"status": "unavailable", "metres": None}}


def test_alert_priority_and_suppression():
    alerts = build_alerts([obj("chair", "obstacle"), obj(position="left", approaching=True)], [])
    assert alerts[0].severity == "critical" and "from your left" in alerts[0].message
    suppressor = DuplicateSuppressor()
    assert all(a.announce for a in suppressor.apply(alerts, now=100))
    assert not any(a.announce for a in suppressor.apply(alerts, now=101))
    assert suppressor.apply(alerts, now=105)[0].announce  # critical repeats sooner


def test_no_message_grants_permission_to_cross():
    assert all("safe to cross" not in text.lower() for text in MESSAGES["en"].values())
    green = {"state": "green", "confidence": 0.9, "verification": {"status": "verified"}}
    assert "Verify the crossing is safe" in build_alerts([], [green])[0].message
    red = {"state": "red", "confidence": 0.9, "verification": {"status": "verified"}}
    assert "state uncertain" in build_alerts([], [green, red])[0].message


def test_text_repeats_and_reading_order():
    seen: dict[str, float] = {}
    assert is_new_text(seen, "Railway Station", now=0)
    assert not is_new_text(seen, "RAILWAY  STATION!", now=5)
    assert is_new_text(seen, "Railway Station", now=60)
    regions = [{"text": t, "box": b} for t, b in
               (("B", [50, 0, 60, 10]), ("C", [0, 30, 10, 40]), ("A", [0, 1, 10, 11]))]
    assert [r["text"] for r in reading_order(regions)] == ["A", "B", "C"]


def test_approaching_heuristic():
    from app.ml.postprocessing import RawDetection
    from app.services.tracking_service import SessionTracker

    tracker = SessionTracker()
    grow = [tracker.is_approaching(RawDetection("car", .9, (0, 0, 50, h), track_id=1), now=t)
            for t, h in enumerate((100, 112, 130))]
    still = [tracker.is_approaching(RawDetection("car", .9, (0, 0, 50, 100), track_id=2), now=t)
             for t in range(4)]
    assert grow == [False, False, True] and not any(still)
