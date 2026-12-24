import logging


def setup_logging(level: str) -> None:
    logging.basicConfig(level=level.upper(), format="%(asctime)s %(levelname)s %(name)s: %(message)s")


def log_system_event(level: str, component: str, message: str) -> None:
    """Write to the console and, when available, to the system_logs table."""
    logging.getLogger(component).log(getattr(logging, level, logging.INFO), message)
    try:
        from app.core.database import session_scope
        from app.models.activity import SystemLog

        with session_scope() as db:
            db.add(SystemLog(level=level, component=component, message=message[:2000]))
    except Exception:
        logging.getLogger(component).debug("system_logs not writable", exc_info=True)
