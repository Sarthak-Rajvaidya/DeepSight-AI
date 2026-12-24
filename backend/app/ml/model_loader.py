"""Loads YOLO checkpoints once at startup and records their status."""
import hashlib
import logging
import os
import threading
import time
from pathlib import Path

from app.core.config import get_config

os.environ.setdefault("YOLO_AUTOINSTALL", "false")  # never pip-install at runtime

logger = logging.getLogger("models")


class ModelUnavailableError(RuntimeError):
    pass


def select_device(requested: str) -> str:
    import torch

    if requested != "auto":
        if requested.startswith("cuda") and not torch.cuda.is_available():
            logger.warning("CUDA requested but unavailable; using CPU")
            return "cpu"
        return requested
    return "cuda:0" if torch.cuda.is_available() else "cpu"


class LoadedModel:
    def __init__(self, path: Path, role: str):
        self.path, self.role = path, role
        self.model = None
        self.device = "cpu"
        self.error: str | None = None
        self.load_seconds: float | None = None
        self.sha256: str | None = None
        self.lock = threading.Lock()  # one inference at a time per model

    def load(self) -> None:
        config = get_config()
        started = time.perf_counter()
        try:
            from ultralytics import YOLO, settings

            settings.update({"sync": False})  # no usage analytics from a camera app
            if not self.path.exists() and not (config.allow_model_download and self.role == "primary"):
                raise FileNotFoundError(f"Weights not found: {self.path.name}. Run scripts/download_models.py")
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.model = YOLO(str(self.path))
            self.device = select_device(config.device)
            self.model.to(self.device)
            self.sha256 = hashlib.sha256(self.path.read_bytes()).hexdigest()
            self.load_seconds = round(time.perf_counter() - started, 2)
            self.error = None
            logger.info("Loaded %s on %s in %ss", self.path.name, self.device, self.load_seconds)
        except Exception as exc:
            self.model = None
            self.error = f"{type(exc).__name__}: {exc}"
            logger.error("Model load failed for %s: %s", self.path.name, self.error)

    def status(self) -> dict:
        import ultralytics

        return {
            "name": self.path.name,
            "role": self.role,
            "ready": self.model is not None,
            "device": self.device,
            "load_seconds": self.load_seconds,
            "sha256": self.sha256,
            "ultralytics_version": ultralytics.__version__,
            "classes": list(self.model.names.values()) if self.model is not None else [],
            "error": self.error,
        }


class ModelRegistry:
    def __init__(self):
        self.models: list[LoadedModel] = []

    def load_all(self) -> None:
        config = get_config()
        self.models = [LoadedModel(config.resolve(config.yolo_model_path), "primary")]
        for extra in filter(None, (p.strip() for p in config.custom_model_paths.split(","))):
            self.models.append(LoadedModel(config.resolve(extra), "custom"))
        for model in self.models:
            model.load()

    @property
    def primary_ready(self) -> bool:
        return bool(self.models) and self.models[0].model is not None


registry = ModelRegistry()
