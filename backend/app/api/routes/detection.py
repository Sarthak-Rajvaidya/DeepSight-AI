import cv2
from fastapi import APIRouter, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse

from app.core.config import PROJECT_DIR, get_config
from app.core.security import origin_allowed, read_upload
from app.ml.model_loader import ModelUnavailableError
from app.schemas.detection import DetectionResponse
from app.services.analysis_service import analyse
from app.services.history_service import record_analysis
from app.services.session_service import sessions
from app.services.settings_service import get_settings
from app.utils.image_utils import InvalidImageError, decode_image

router = APIRouter(tags=["detection"])
SESSION_PATTERN = r"^[A-Za-z0-9-]{8,64}$"
SAMPLES = PROJECT_DIR / "sample_data"


def process(data: bytes, source: str, session_id: str | None = None) -> dict:
    image = decode_image(data)
    settings = get_settings()[0].model_dump()
    if session_id is None:
        result = analyse(image, settings)
        result["persisted"] = record_analysis(result, source, None, settings["save_history"])
        return result
    session = sessions.get(session_id)
    with session.lock:  # tracker and verifier are stateful
        result = analyse(image, settings, session)
        result["persisted"] = record_analysis(result, source, session, settings["save_history"])
    return result


@router.post("/api/detection/image", response_model=DetectionResponse)
def detect_image(file: UploadFile = File(...)):
    return process(read_upload(file), "image")


@router.post("/api/detection/frame", response_model=DetectionResponse)
def detect_frame(file: UploadFile = File(...), session_id: str = Form(..., pattern=SESSION_PATTERN)):
    return process(read_upload(file), "frame", session_id)


@router.get("/api/samples")
def list_samples():
    """Demo mode: real inference on bundled sample images."""
    return [p.name for p in sorted(SAMPLES.glob("*")) if p.suffix.lower() in {".jpg", ".png"}]


@router.get("/api/samples/{name}")
def get_sample(name: str):
    if name not in list_samples():
        raise HTTPException(404, "Unknown sample")
    return FileResponse(SAMPLES / name)


@router.websocket("/ws/detection")
async def detection_socket(websocket: WebSocket, session_id: str = ""):
    """Binary JPEG in, JSON out. The client sends the next frame after each reply."""
    import re

    if not origin_allowed(websocket.headers.get("origin")) or not re.match(SESSION_PATTERN, session_id):
        await websocket.close(code=1008)
        return
    await websocket.accept()
    limit = int(get_config().max_upload_mb * 1024 * 1024)
    try:
        while True:
            message = await websocket.receive()
            if message["type"] == "websocket.disconnect":
                break
            data = message.get("bytes")
            if not data or len(data) > limit:
                await websocket.send_json({"error": "Send one binary image within the size limit"})
                continue
            try:
                await websocket.send_json(await run_in_threadpool(process, data, "websocket", session_id))
            except (InvalidImageError, ModelUnavailableError) as exc:
                await websocket.send_json({"error": str(exc)})
            except (cv2.error, RuntimeError):
                await websocket.send_json({"error": "Inference failed"})
    except WebSocketDisconnect:
        pass
