from fastapi import APIRouter, File, Form, UploadFile

from app.api.routes.detection import SESSION_PATTERN, process
from app.core.security import read_upload
from app.ml.model_loader import registry
from app.schemas.traffic import TrafficResponse
from app.services.sign_service import sign_support
from app.services.traffic_service import DISCLAIMER

router = APIRouter(prefix="/api/traffic", tags=["traffic"])


@router.post("/analyze", response_model=TrafficResponse)
def analyze(file: UploadFile = File(...), session_id: str | None = Form(None, pattern=SESSION_PATTERN)):
    """With session_id, consecutive calls are verified over time."""
    result = process(read_upload(file), "traffic", session_id)
    classes = {c for m in registry.models if m.model is not None for c in m.model.names.values()}
    result["signs"] = [o for o in result["detections"] if o["category"] == "traffic_sign"]
    result["sign_support"] = sign_support(classes)
    result["disclaimer"] = DISCLAIMER
    return result
