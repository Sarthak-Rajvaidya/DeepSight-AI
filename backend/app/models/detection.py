from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class DetectionHistory(Base):
    __tablename__ = "detection_history"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    detected_class: Mapped[str] = mapped_column(String(64), index=True)
    confidence: Mapped[float]
    bounding_box: Mapped[list] = mapped_column(JSON)
    estimated_distance: Mapped[float | None]
    distance_status: Mapped[str] = mapped_column(String(16))
    relative_position: Mapped[str] = mapped_column(String(8))
    source: Mapped[str] = mapped_column(String(16))  # image | frame | websocket | traffic
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)


class HazardAlert(Base):
    __tablename__ = "hazard_alerts"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    detection_id: Mapped[int | None] = mapped_column(ForeignKey("detection_history.id", ondelete="SET NULL"))
    hazard_type: Mapped[str] = mapped_column(String(32))
    severity: Mapped[str] = mapped_column(String(16))
    description: Mapped[str] = mapped_column(String(300))
    confidence: Mapped[float]
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), index=True)
    detection: Mapped[DetectionHistory | None] = relationship()
