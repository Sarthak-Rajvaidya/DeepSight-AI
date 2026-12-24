from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import delete, func, select

from app.core.database import session_scope
from app.models import DetectionHistory, HazardAlert, OcrHistory

router = APIRouter(prefix="/api/history", tags=["history"])


def _rows(db, model, limit, offset):
    query = select(model).order_by(model.timestamp.desc(), model.id.desc()).limit(limit).offset(offset)
    columns = [c.name for c in model.__table__.columns if c.name != "user_id"]
    return [{name: getattr(row, name) for name in columns} for row in db.scalars(query)]


@router.get("")
def history(limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0)):
    try:
        with session_scope() as db:
            out = {}
            for key, model in (("detections", DetectionHistory), ("hazards", HazardAlert), ("ocr", OcrHistory)):
                out[key] = _rows(db, model, limit, offset)
                out[f"{key}_total"] = db.scalar(select(func.count()).select_from(model))
            return out
    except Exception as exc:
        raise HTTPException(503, "History database is unavailable") from exc


@router.delete("", status_code=204)
def clear_history():
    """Privacy control: erase all stored detections, alerts and text."""
    try:
        with session_scope() as db:
            for model in (HazardAlert, DetectionHistory, OcrHistory):
                db.execute(delete(model))
    except Exception as exc:
        raise HTTPException(503, "History database is unavailable") from exc
