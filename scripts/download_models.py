"""Download the pretrained weights into backend/weights (needs internet once).

    python scripts/download_models.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.ml.model_loader import registry  # noqa: E402
from app.services.ocr_service import ocr_service  # noqa: E402

registry.load_all()
ocr_service.load()
for status in [m.status() for m in registry.models] + [ocr_service.status()]:
    print(f"{status['name']}: {'ready' if status['ready'] else status['error']}")
sys.exit(0 if registry.primary_ready and ocr_service.reader else 1)
