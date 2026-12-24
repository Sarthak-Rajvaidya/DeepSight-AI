"""Tests use real models and a real PostgreSQL database (TEST_DATABASE_URL).

The test database is emptied, so it must never be the development database.
"""
import io
import os
from pathlib import Path

os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://deepsight:deepsight_dev@localhost:5432/deepsight_test")

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.core.database import Base, database_status, get_engine
from app.services.settings_service import reset_cache

SAMPLES = Path(__file__).resolve().parents[2] / "sample_data"


@pytest.fixture(scope="session")
def database():
    if not database_status()["connected"]:
        pytest.skip("PostgreSQL test database is not reachable")
    assert get_engine().url.database.endswith("_test"), "refusing to wipe a non-test database"
    from alembic import command
    from alembic.config import Config

    Base.metadata.drop_all(get_engine())
    with get_engine().begin() as conn:
        conn.exec_driver_sql("DROP TABLE IF EXISTS alembic_version")
    command.upgrade(Config(str(Path(__file__).resolve().parents[1] / "alembic.ini")), "head")


@pytest.fixture(scope="session")
def client(database):
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def clean(request):
    if "client" not in request.fixturenames:
        yield
        return
    request.getfixturevalue("client")
    with get_engine().begin() as conn:
        for table in ("hazard_alerts", "detection_history", "ocr_history", "user_settings"):
            conn.exec_driver_sql(f"DELETE FROM {table}")
    reset_cache()
    yield


def upload(name: str) -> dict:
    return {"file": (name, (SAMPLES / name).read_bytes())}


def png_bytes(size=(320, 240), colour="gray") -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, colour).save(buffer, "PNG")
    return buffer.getvalue()
