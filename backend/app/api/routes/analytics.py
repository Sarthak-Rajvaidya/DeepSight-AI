from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException
from sqlalchemy import func, select

from app.core.database import session_scope
from app.models import DetectionHistory, HazardAlert, OcrHistory

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/summary")
def summary():
    """Counts of rows actually stored; nothing is seeded or simulated."""
    try:
        with session_scope() as db:
            count = lambda model: db.scalar(select(func.count()).select_from(model))
            by_class = db.execute(select(DetectionHistory.detected_class, func.count())
                                  .group_by(DetectionHistory.detected_class)
                                  .order_by(func.count().desc()).limit(10)).all()
            today = datetime.now(timezone.utc).date()
            days = [today - timedelta(days=i) for i in range(6, -1, -1)]
            since = datetime.combine(days[0], datetime.min.time(), timezone.utc)
            daily = {d.isoformat(): {"date": d.isoformat(), "detections": 0, "hazards": 0, "ocr": 0}
                     for d in days}
            for key, model in (("detections", DetectionHistory), ("hazards", HazardAlert), ("ocr", OcrHistory)):
                for stamp in db.scalars(select(model.timestamp).where(model.timestamp >= since)):
                    day = stamp.astimezone(timezone.utc).date().isoformat()
                    if day in daily:
                        daily[day][key] += 1
            return {"total_detections": count(DetectionHistory), "hazard_alerts": count(HazardAlert),
                    "ocr_operations": count(OcrHistory),
                    "by_class": [{"name": n, "count": c} for n, c in by_class],
                    "daily": list(daily.values())}
    except Exception as exc:
        raise HTTPException(503, "Analytics database is unavailable") from exc
