from pydantic import BaseModel


class TextRegion(BaseModel):
    text: str
    confidence: float
    box: list[float]
    accepted: bool


class OcrResponse(BaseModel):
    text: str
    mean_confidence: float | None
    regions: list[TextRegion]
    processing_ms: float
    announcement: str | None
    persisted: bool
