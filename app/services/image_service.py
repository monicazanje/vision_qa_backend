import hashlib
import io

from fastapi import HTTPException, status
from PIL import Image

from app.config import settings


def validate_and_hash(data: bytes) -> str:
    """Validates the uploaded frame and returns its exact hash (§5.3 steps 3-4).

    - 413 if the payload is larger than the configured limit.
    - 400 if the bytes aren't a decodable image.
    """
    if len(data) > settings.max_image_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Image too large",
        )
    try:
        Image.open(io.BytesIO(data)).verify()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid image"
        )
    return hashlib.sha256(data).hexdigest()
