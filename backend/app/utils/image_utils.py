import io
import warnings

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_PIXELS = 25_000_000
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP", "BMP"}


class InvalidImageError(ValueError):
    pass


def decode_image(data: bytes) -> np.ndarray:
    """Validate untrusted bytes and return an upright BGR image. Nothing is written to disk."""
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            image = Image.open(io.BytesIO(data))
            if image.format not in ALLOWED_FORMATS:
                raise InvalidImageError("Only JPEG, PNG, WEBP and BMP images are supported")
            if image.width * image.height > MAX_PIXELS:
                raise InvalidImageError("Image resolution is too large")
            if image.width < 32 or image.height < 32:
                raise InvalidImageError("Image is too small to analyse")
            image = ImageOps.exif_transpose(image).convert("RGB")
    except InvalidImageError:
        raise
    # ImportError: Ultralytics patches Image.open and tries an optional HEIF plugin on bad input.
    except (UnidentifiedImageError, OSError, ValueError, ImportError, Image.DecompressionBombError,
            Image.DecompressionBombWarning) as exc:
        raise InvalidImageError("File is not a readable image") from exc
    return np.ascontiguousarray(np.asarray(image)[:, :, ::-1])
