import logging

from sqlalchemy import select

from app.core.config import get_config
from app.core.database import session_scope
from app.models import UserSettings
from app.schemas.settings import Settings
from app.services.history_service import default_user_id

logger = logging.getLogger("settings")
_cache: Settings | None = None


def _defaults() -> Settings:
    return Settings(confidence_threshold=get_config().confidence_threshold)


def get_settings() -> tuple[Settings, bool]:
    """Return (settings, persisted). Falls back to the last known values."""
    global _cache
    try:
        with session_scope() as db:
            row = db.scalar(select(UserSettings).where(UserSettings.user_id == default_user_id(db)))
            _cache = Settings.model_validate(row, from_attributes=True) if row else _defaults()
        return _cache, True
    except Exception:
        return _cache or _defaults(), False


def save_settings(settings: Settings) -> tuple[Settings, bool]:
    global _cache
    _cache = settings
    try:
        with session_scope() as db:
            user_id = default_user_id(db)
            row = db.scalar(select(UserSettings).where(UserSettings.user_id == user_id))
            if row is None:
                row = UserSettings(user_id=user_id)
                db.add(row)
            for key, value in settings.model_dump().items():
                setattr(row, key, value)
        return settings, True
    except Exception:
        logger.warning("Settings kept in memory only: database not available")
        return settings, False


def reset_cache() -> None:
    global _cache
    _cache = None
