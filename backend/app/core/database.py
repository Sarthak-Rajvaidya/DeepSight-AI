"""SQLAlchemy engine and session handling.

The database is deliberately non-critical: if PostgreSQL is down, detection and
OCR keep working and responses report ``persisted: false``.
"""
from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_config


class Base(DeclarativeBase):
    pass


@lru_cache
def get_engine():
    url = get_config().database_url
    args = {"connect_timeout": 3} if url.startswith("postgresql") else {}
    return create_engine(url, pool_pre_ping=True, connect_args=args)


@contextmanager
def session_scope() -> Iterator[Session]:
    session = sessionmaker(get_engine(), expire_on_commit=False)()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def database_status() -> dict:
    """Report connectivity and whether the migrations have been applied."""
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
            try:
                revision = conn.execute(text("SELECT version_num FROM alembic_version")).scalar()
            except Exception:
                revision = None
        return {"connected": True, "schema_revision": revision, "ready": revision is not None}
    except Exception as exc:  # connection errors must not break health checks
        return {"connected": False, "schema_revision": None, "ready": False, "error": type(exc).__name__}
