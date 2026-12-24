"""Persistence. Only labels, boxes and recognised text are stored, never images."""
import logging
from datetime import datetime, timedelta, timezone
import time

from sqlalchemy import delete, select

from app.core.config import get_config
from app.core.database import session_scope
from app.models import DetectionHistory, HazardAlert, OcrHistory, SystemLog, User
from app.services.session_service import StreamSession

logger = logging.getLogger("history")
ALERT_LOG_SECONDS = 30.0


def default_user_id(db) -> int:
    user = db.scalar(select(User).where(User.username == "local"))
    if user is None:
        user = User(username="local")
        db.add(user)
        db.flush()
    return user.id


def ensure_default_user() -> None:
    """Create the local profile at startup so concurrent first requests cannot race."""
    try:
        with session_scope() as db:
            default_user_id(db)
    except Exception:
        logger.info("Default user not created: database not available")


def record_analysis(result: dict, source: str, session: StreamSession | None, save: bool) -> bool:
    """Streams log each tracked object once; single images log every detection."""
    if not save:
        return False
    if session:
        rows = [o for o in result["detections"]
                if o["track_id"] is not None and o["track_id"] not in session.logged_tracks]
    else:
        rows = result["detections"]
    now = time.monotonic()
    hazards = [a for a in result["alerts"] if a["severity"] in ("critical", "high")
               and (not session or now - session.alert_log.get(a["key"], -1e9) >= ALERT_LOG_SECONDS)]
    try:
        with session_scope() as db:
            user_id = default_user_id(db)
            for obj in rows:
                db.add(DetectionHistory(
                    user_id=user_id, detected_class=obj["class_name"], confidence=obj["confidence"],
                    bounding_box=obj["box"], estimated_distance=obj["distance"]["metres"],
                    distance_status=obj["distance"]["status"], relative_position=obj["position"],
                    source=source))
            for alert in hazards:
                db.add(HazardAlert(user_id=user_id, hazard_type=alert["hazard_type"],
                                   severity=alert["severity"], description=alert["message"][:300],
                                   confidence=alert["confidence"]))
    except Exception:
        logger.warning("Could not persist analysis (is PostgreSQL running and migrated?)")
        return False
    if session:
        session.logged_tracks.update(o["track_id"] for o in rows)
        session.alert_log.update({a["key"]: now for a in hazards})
        if len(session.logged_tracks) > 2000:
            session.logged_tracks.clear()
    return True


def record_ocr(result: dict, language: str, save: bool) -> bool:
    if not save or not result["text"]:
        return False
    try:
        with session_scope() as db:
            db.add(OcrHistory(user_id=default_user_id(db), extracted_text=result["text"][:5000],
                              mean_confidence=result["mean_confidence"], language=language))
        return True
    except Exception:
        logger.warning("Could not persist OCR result")
        return False


def purge_expired() -> None:
    days = get_config().history_retention_days
    if days <= 0:
        return
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    try:
        with session_scope() as db:
            for model in (HazardAlert, DetectionHistory, OcrHistory, SystemLog):
                db.execute(delete(model).where(model.timestamp < cutoff))
    except Exception:
        logger.info("Retention purge skipped: database not available")
