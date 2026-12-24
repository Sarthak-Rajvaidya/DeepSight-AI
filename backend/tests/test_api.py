from app.core.database import database_status
from app.ml.model_loader import registry
from app.services.ocr_service import ocr_service
from tests.conftest import png_bytes, upload

SESSION = "test-session-0001"


def test_health_and_database(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok"
    assert database_status() == {"connected": True, "schema_revision": "0001", "ready": True}


def test_model_initialisation(client):
    model = client.get("/api/models/status").json()["detection"][0]
    assert model["ready"] and "person" in model["classes"] and len(model["sha256"]) == 64


def test_image_detection_and_history(client):
    response = client.post("/api/detection/image", files=upload("street_bus_people.jpg"))
    assert response.status_code == 200
    body = response.json()
    names = [o["class_name"] for o in body["detections"]]
    assert "bus" in names and names.count("person") >= 3
    assert all(0 <= o["confidence"] <= 1 and len(o["box"]) == 4 for o in body["detections"])
    assert any(a["message"].startswith("Multiple pedestrians") for a in body["alerts"])
    assert body["persisted"]
    history = client.get("/api/history").json()
    assert history["detections_total"] == len(names) and history["hazards_total"] >= 1
    summary = client.get("/api/analytics/summary").json()
    assert summary["total_detections"] == len(names)
    assert summary["daily"][-1]["detections"] == len(names)


def test_frames_are_tracked_logged_once_and_not_repeated(client):
    def frame():
        return client.post("/api/detection/frame", files=upload("street_bus_people.jpg"),
                           data={"session_id": SESSION}).json()

    first, second = frame(), frame()
    assert any(o["track_id"] is not None for o in second["detections"])
    assert any(a["announce"] for a in first["alerts"])
    assert not any(a["announce"] for a in second["alerts"])
    total = client.get("/api/history").json()["detections_total"]
    frame()
    assert client.get("/api/history").json()["detections_total"] == total


def test_websocket(client):
    from tests.conftest import SAMPLES

    with client.websocket_connect("/ws/detection?session_id=websocket-test-1") as socket:
        socket.send_bytes((SAMPLES / "street_bus_people.jpg").read_bytes())
        assert any(o["class_name"] == "bus" for o in socket.receive_json()["detections"])
        socket.send_bytes(b"not an image")
        assert "error" in socket.receive_json()


def test_ocr(client):
    body = client.post("/api/ocr/read", files=upload("synthetic_sign_station.png")).json()
    assert "RAILWAY" in body["text"].upper() and "STATION" in body["text"].upper()
    assert body["announcement"].startswith("Text detected:") and body["persisted"]
    assert client.get("/api/history").json()["ocr_total"] == 1


def test_traffic_light_is_verified_over_frames(client):
    states = []
    for _ in range(4):
        body = client.post("/api/traffic/analyze", files=upload("synthetic_light_red.png"),
                           data={"session_id": "traffic-test-01"}).json()
        states.append(body["traffic_lights"][0]["verification"]["status"])
    assert body["traffic_lights"][0]["state"] == "red"
    assert states[-1] == "verified" and states[0] == "verifying"
    assert "Never cross" in body["disclaimer"]


def test_light_must_be_reverified_after_disappearing(client):
    def send(files):
        return client.post("/api/traffic/analyze", files=files, data={"session_id": "traffic-gap-01"}).json()

    for _ in range(4):
        send(upload("synthetic_light_red.png"))
    send({"file": ("blank.png", png_bytes())})
    body = send(upload("synthetic_light_red.png"))
    assert body["traffic_lights"][0]["verification"]["status"] == "verifying"


def test_invalid_images(client):
    for data, status in ((b"definitely not an image", 400), (b"", 400), (png_bytes((8, 8)), 400),
                         (b"0" * (9 * 1024 * 1024), 413)):
        response = client.post("/api/detection/image", files={"file": ("x.png", data)})
        assert response.status_code == status, response.text


def test_blank_image_gives_no_detections(client):
    body = client.post("/api/detection/image", files={"file": ("blank.png", png_bytes())}).json()
    assert body["detections"] == [] and body["alerts"] == []


def test_model_unavailable(client, monkeypatch):
    monkeypatch.setattr(registry.models[0], "model", None)
    response = client.post("/api/detection/image", files={"file": ("a.png", png_bytes())})
    assert response.status_code == 503
    assert client.get("/api/health").json()["status"] == "degraded"


def test_ocr_model_unavailable(client, monkeypatch):
    monkeypatch.setattr(ocr_service, "reader", None)
    monkeypatch.setattr(ocr_service, "load", lambda: None)
    assert client.post("/api/ocr/read", files={"file": ("a.png", png_bytes())}).status_code == 503


def test_detection_survives_database_outage(client, monkeypatch):
    from app.services import history_service, settings_service

    def broken():
        raise ConnectionError("database down")

    monkeypatch.setattr(history_service, "session_scope", broken)
    monkeypatch.setattr(settings_service, "session_scope", broken)
    body = client.post("/api/detection/image", files=upload("street_bus_people.jpg")).json()
    assert body["detections"] and body["persisted"] is False


def test_settings_roundtrip_and_validation(client):
    current = client.get("/api/settings").json()["settings"]
    current.update(voice_volume=0.5, save_history=False)
    assert client.put("/api/settings", json=current).json()["persisted"]
    assert client.get("/api/settings").json()["settings"]["voice_volume"] == 0.5
    body = client.post("/api/detection/image", files=upload("street_bus_people.jpg")).json()
    assert body["persisted"] is False and client.get("/api/history").json()["detections_total"] == 0
    assert client.put("/api/settings", json={**current, "confidence_threshold": 2}).status_code == 422
    assert client.put("/api/settings", json={**current, "language": "hi"}).status_code == 422


def test_clear_history_and_samples(client):
    client.post("/api/detection/image", files=upload("street_bus_people.jpg"))
    assert client.delete("/api/history").status_code == 204
    assert client.get("/api/history").json()["detections_total"] == 0
    assert "street_bus_people.jpg" in client.get("/api/samples").json()
    assert client.get("/api/samples/..%2F..%2FREADME.md").status_code == 404
