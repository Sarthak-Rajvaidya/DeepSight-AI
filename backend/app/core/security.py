"""Input hardening. There is no user authentication in this prototype (PLANNED),
so the server should only listen on localhost or a trusted network."""
from fastapi import HTTPException, UploadFile

from app.core.config import get_config


def read_upload(file: UploadFile) -> bytes:
    limit = int(get_config().max_upload_mb * 1024 * 1024)
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, f"Image is larger than {get_config().max_upload_mb} MB")
    if not data:
        raise HTTPException(400, "Uploaded file is empty")
    return data


def origin_allowed(origin: str | None) -> bool:
    """WebSockets bypass CORS, so the Origin header is checked explicitly."""
    return origin is None or origin in get_config().cors_origin_list
