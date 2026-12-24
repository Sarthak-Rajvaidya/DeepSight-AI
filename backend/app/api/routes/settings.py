from fastapi import APIRouter

from app.schemas.settings import Settings, SettingsResponse
from app.services.settings_service import get_settings, save_settings

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("", response_model=SettingsResponse)
def read_settings():
    settings, persisted = get_settings()
    return {"settings": settings, "persisted": persisted}


@router.put("", response_model=SettingsResponse)
def update_settings(settings: Settings):
    saved, persisted = save_settings(settings)
    return {"settings": saved, "persisted": persisted}
