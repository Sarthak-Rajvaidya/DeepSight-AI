"""Text recognition with EasyOCR (CRAFT text-region detector + CRNN recogniser)."""
import logging
import threading
import time

import numpy as np

from app.core.config import get_config
from app.ml.model_loader import ModelUnavailableError, select_device
from app.ml.preprocessing import prepare_for_ocr

logger = logging.getLogger("ocr")
REPEAT_SECONDS = 30.0


class OcrService:
    def __init__(self):
        self.reader = None
        self.error: str | None = None
        self.lock = threading.Lock()

    @property
    def languages(self) -> list[str]:
        return [c.strip() for c in get_config().ocr_languages.split(",") if c.strip()]

    def load(self) -> None:
        config = get_config()
        try:
            import easyocr

            directory = config.resolve(config.ocr_model_dir)
            directory.mkdir(parents=True, exist_ok=True)
            self.reader = easyocr.Reader(
                self.languages, gpu=select_device(config.device) != "cpu",
                model_storage_directory=str(directory),
                download_enabled=config.allow_model_download, verbose=False)
            self.error = None
        except Exception as exc:
            self.reader, self.error = None, f"{type(exc).__name__}: {exc}"
            logger.error("OCR load failed: %s", self.error)

    def status(self) -> dict:
        import easyocr

        return {"name": "EasyOCR", "ready": self.reader is not None, "languages": self.languages,
                "version": easyocr.__version__, "error": self.error}

    def read(self, image: np.ndarray) -> dict:
        with self.lock:
            if self.reader is None:
                self.load()
            if self.reader is None:
                raise ModelUnavailableError("OCR model is not loaded")
            started = time.perf_counter()
            prepared, scale = prepare_for_ocr(image)
            results = self.reader.readtext(prepared, paragraph=False)
        regions = []
        for polygon, text, confidence in results:
            xs, ys = [p[0] / scale for p in polygon], [p[1] / scale for p in polygon]
            regions.append({"text": text.strip(), "confidence": round(float(confidence), 3),
                            "box": [round(float(v), 1) for v in (min(xs), min(ys), max(xs), max(ys))],
                            "accepted": float(confidence) >= get_config().ocr_min_confidence})
        ordered = reading_order([r for r in regions if r["accepted"] and r["text"]])
        mean = sum(r["confidence"] for r in ordered) / len(ordered) if ordered else None
        return {"text": " ".join(r["text"] for r in ordered),
                "mean_confidence": None if mean is None else round(mean, 3),
                "regions": regions,
                "processing_ms": round((time.perf_counter() - started) * 1000, 1)}


def reading_order(regions: list[dict]) -> list[dict]:
    """Top-to-bottom lines, left-to-right inside a line."""
    lines: list[list[dict]] = []
    for region in sorted(regions, key=lambda r: (r["box"][1] + r["box"][3]) / 2):
        centre = (region["box"][1] + region["box"][3]) / 2
        if lines:
            first = lines[-1][0]["box"]
            if abs(centre - (first[1] + first[3]) / 2) < 0.6 * (first[3] - first[1]):
                lines[-1].append(region)
                continue
        lines.append([region])
    return [r for line in lines for r in sorted(line, key=lambda r: r["box"][0])]


def is_new_text(spoken: dict[str, float], text: str, now: float | None = None) -> bool:
    now = time.monotonic() if now is None else now
    key = "".join(c for c in text.lower() if c.isalnum())
    if not key or now - spoken.get(key, -1e9) < REPEAT_SECONDS:
        return False
    spoken[key] = now
    return True


ocr_service = OcrService()
