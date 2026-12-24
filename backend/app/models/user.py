from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    """Single local profile for now; authentication is PLANNED. No biometrics."""

    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(64), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    settings: Mapped["UserSettings"] = relationship(back_populates="user", cascade="all, delete-orphan")


class UserSettings(Base):
    __tablename__ = "user_settings"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    voice_enabled: Mapped[bool] = mapped_column(default=True)
    voice_volume: Mapped[float] = mapped_column(default=1.0)
    speech_rate: Mapped[float] = mapped_column(default=1.0)
    voice_name: Mapped[str] = mapped_column(String(120), default="")
    language: Mapped[str] = mapped_column(String(8), default="en")
    confidence_threshold: Mapped[float] = mapped_column(default=0.4)
    alert_frequency: Mapped[str] = mapped_column(String(8), default="normal")
    speak_distance: Mapped[bool] = mapped_column(default=False)
    mirror_positions: Mapped[bool] = mapped_column(default=False)
    camera_facing: Mapped[str] = mapped_column(String(16), default="environment")
    frame_interval_ms: Mapped[int] = mapped_column(default=700)
    large_text: Mapped[bool] = mapped_column(default=False)
    high_contrast: Mapped[bool] = mapped_column(default=False)
    reduce_motion: Mapped[bool] = mapped_column(default=False)
    save_history: Mapped[bool] = mapped_column(default=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(),
                                                 onupdate=func.now())
    user: Mapped[User] = relationship(back_populates="settings")
