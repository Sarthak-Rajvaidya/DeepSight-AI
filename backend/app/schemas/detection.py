from typing import Literal

from pydantic import BaseModel


class Distance(BaseModel):
    status: Literal["measured", "estimated", "unavailable"]
    metres: float | None = None
    min_metres: float | None = None
    max_metres: float | None = None
    confidence: str | None = None
    method: str | None = None
    reason: str | None = None


class DetectedObject(BaseModel):
    class_name: str
    category: str
    confidence: float
    box: list[float]
    track_id: int | None
    position: Literal["left", "centre", "right"]
    in_path: bool
    approaching: bool
    distance: Distance


class Alert(BaseModel):
    key: str
    hazard_type: str
    severity: Literal["critical", "high", "medium", "low"]
    message: str
    confidence: float
    announce: bool


class ImageSize(BaseModel):
    width: int
    height: int


class Verification(BaseModel):
    status: Literal["verified", "verifying", "uncertain", "single_image"]
    consecutive_frames: int
    required_frames: int


class TrafficLight(BaseModel):
    state: Literal["red", "yellow", "green", "unknown"]
    state_score: float
    confidence: float
    box: list[float]
    position: str
    verification: Verification


class DetectionResponse(BaseModel):
    image: ImageSize
    detections: list[DetectedObject]
    traffic_lights: list[TrafficLight]
    alerts: list[Alert]
    processing_ms: float
    persisted: bool
