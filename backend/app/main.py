import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import analytics, detection, health, history, ocr, settings, traffic
from app.core.config import get_config
from app.ml.model_loader import ModelUnavailableError, registry
from app.services.history_service import ensure_default_user, purge_expired
from app.services.ocr_service import ocr_service
from app.utils.image_utils import InvalidImageError
from app.utils.logging import log_system_event, setup_logging

logger = logging.getLogger("api")


@asynccontextmanager
async def lifespan(_: FastAPI):
    config = get_config()
    setup_logging(config.log_level)
    registry.load_all()  # once per process
    if config.preload_ocr:
        ocr_service.load()
    ensure_default_user()
    purge_expired()
    log_system_event("INFO" if registry.primary_ready else "ERROR", "startup",
                     f"Started; detection_ready={registry.primary_ready}")
    yield


app = FastAPI(title="DeepSight AI API", version="0.45.0", lifespan=lifespan,
              description="Prototype assistive vision API. Not a mobility or safety device.")
app.add_middleware(CORSMiddleware, allow_origins=get_config().cors_origin_list,
                   allow_methods=["GET", "POST", "PUT", "DELETE"], allow_headers=["Content-Type"])


@app.exception_handler(InvalidImageError)
async def invalid_image(_: Request, exc: InvalidImageError):
    return JSONResponse({"detail": str(exc)}, status_code=400)


@app.exception_handler(ModelUnavailableError)
async def model_unavailable(_: Request, exc: ModelUnavailableError):
    return JSONResponse({"detail": str(exc)}, status_code=503)


@app.exception_handler(Exception)
async def unexpected(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse({"detail": "Internal error. Treat the analysis as unavailable."}, status_code=500)


for module in (health, detection, ocr, traffic, history, analytics, settings):
    app.include_router(module.router)
