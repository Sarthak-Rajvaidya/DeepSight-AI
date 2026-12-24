from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    voice_enabled: bool = True
    voice_volume: float = Field(1.0, ge=0, le=1)
    speech_rate: float = Field(1.0, ge=0.5, le=2)
    voice_name: str = Field("", max_length=120)
    language: Literal["en"] = "en"  # hi / mr are PLANNED
    confidence_threshold: float = Field(0.4, ge=0.1, le=0.95)
    alert_frequency: Literal["low", "normal", "high"] = "normal"
    speak_distance: bool = False
    mirror_positions: bool = False
    camera_facing: Literal["environment", "user"] = "environment"
    frame_interval_ms: int = Field(700, ge=200, le=5000)
    large_text: bool = False
    high_contrast: bool = False
    reduce_motion: bool = False
    save_history: bool = True


class SettingsResponse(BaseModel):
    settings: Settings
    persisted: bool
