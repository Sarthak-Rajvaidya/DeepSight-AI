from pydantic import BaseModel

from app.schemas.detection import DetectedObject, DetectionResponse


class SignSupport(BaseModel):
    sign: str
    supported: bool


class TrafficResponse(DetectionResponse):
    signs: list[DetectedObject]
    sign_support: list[SignSupport]
    disclaimer: str
