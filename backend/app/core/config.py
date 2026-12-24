"""Application configuration. Every value can be overridden in backend/.env."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent


class Config(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    database_url: str = "postgresql+psycopg://deepsight:deepsight_dev@localhost:5432/deepsight"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"

    yolo_model_path: str = "weights/yolo11n.pt"
    custom_model_paths: str = ""  # comma separated, e.g. weights/potholes.pt,weights/signs.pt
    allow_model_download: bool = True
    device: str = "auto"  # auto | cpu | cuda:0
    inference_image_size: int = 640
    confidence_threshold: float = 0.40

    ocr_languages: str = "en"
    ocr_model_dir: str = "weights/easyocr"
    ocr_min_confidence: float = 0.30
    preload_ocr: bool = True

    camera_focal_length_px: float | None = None  # set after calibration
    camera_calibration_width: int | None = None  # image width used when calibrating
    camera_horizontal_fov_deg: float = 65.0  # assumption used when uncalibrated
    max_distance_estimate_m: float = 15.0

    max_upload_mb: float = 8.0
    history_retention_days: int = 30
    log_level: str = "INFO"

    def resolve(self, value: str) -> Path:
        path = Path(value)
        return path if path.is_absolute() else BACKEND_DIR / path

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_config() -> Config:
    return Config()
