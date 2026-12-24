from fastapi import APIRouter

from app.core.database import database_status
from app.ml.model_loader import registry
from app.services.features import FEATURES
from app.services.ocr_service import ocr_service
from app.services.sign_service import sign_support

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/health")
def health():
    database = database_status()
    ready = registry.primary_ready
    return {"status": "ok" if ready and database["ready"] else "degraded",
            "detection_ready": ready, "ocr_ready": ocr_service.reader is not None,
            "database": database}


@router.get("/models/status")
def models_status():
    classes = set()
    for model in registry.models:
        if model.model is not None:
            classes.update(model.model.names.values())
    return {"detection": [m.status() for m in registry.models], "ocr": ocr_service.status(),
            "sign_support": sign_support(classes),
            "depth": {"name": None, "ready": False, "note": "No depth model or sensor integrated"}}


@router.get("/features")
def features():
    return FEATURES
