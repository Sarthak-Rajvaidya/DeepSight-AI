from fastapi import APIRouter, File, Form, UploadFile

from app.core.security import read_upload
from app.schemas.ocr import OcrResponse
from app.services.history_service import record_ocr
from app.services.ocr_service import is_new_text, ocr_service
from app.services.session_service import sessions
from app.services.settings_service import get_settings
from app.utils.image_utils import decode_image

router = APIRouter(prefix="/api/ocr", tags=["ocr"])


@router.post("/read", response_model=OcrResponse)
def read_text(file: UploadFile = File(...),
              session_id: str | None = Form(None, pattern=r"^[A-Za-z0-9-]{8,64}$")):
    result = ocr_service.read(decode_image(read_upload(file)))
    fresh = bool(result["text"])
    if fresh and session_id:
        fresh = is_new_text(sessions.get(session_id).spoken_text, result["text"])
    result["announcement"] = f"Text detected: {result['text'][:300]}" if fresh else None
    result["persisted"] = record_ocr(result, ",".join(ocr_service.languages),
                                     get_settings()[0].save_history)
    return result
