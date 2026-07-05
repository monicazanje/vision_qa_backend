import json
import time

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas.qa import QaResponse
from app.config import settings
from app.db import crud
from app.db.models import User
from app.db.session import get_session
from app.deps import get_current_user
from app.services.cache import get_cache
from app.services.image_service import validate_and_hash
from app.services.vlm_router import get_vlm_router

router = APIRouter(prefix="/qa", tags=["qa"])


async def enforce_rate_limit(user: User = Depends(get_current_user)) -> User:
    """Per-user quota via a Redis counter (§5.3 step 2). Fails open if Redis
    is down."""
    cache = get_cache()
    key = f"rl:{user.id}"
    if not await cache.allow(key, settings.rate_limit_per_minute, 60):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded. Try again shortly.",
        )
    return user


@router.post("/ask", response_model=QaResponse)
async def ask(
    image: UploadFile = File(...),
    question: str = Form(...),
    context: str | None = Form(None),
    user: User = Depends(enforce_rate_limit),
    session: AsyncSession = Depends(get_session),
) -> QaResponse:
    """The on-demand plane (doc §5.3): auth → rate-limit → validate → hash →
    cache lookup → VLM → persist → cache set → respond."""
    start = time.perf_counter()

    data = await image.read()
    frame_hash = validate_and_hash(data)  # 413 / 400 on bad payloads
    labels = [c.strip() for c in context.split(",") if c.strip()] if context else []

    cache = get_cache()
    cache_key = cache.key(frame_hash, question)

    # Cache lookup — identical (frame, question) returns instantly (§5.3 step 5).
    hit = await cache.get(cache_key)
    if hit is not None:
        payload = json.loads(hit)
        latency = int((time.perf_counter() - start) * 1000)
        await crud.create_history(
            session,
            user_id=user.id,
            question=question,
            answer=payload["answer"],
            provider=payload["provider"],
            latency_ms=latency,
            cache_hit=True,
        )
        return QaResponse(
            answer=payload["answer"],
            latency_ms=latency,
            provider=payload["provider"],
            cached=True,
        )

    # Miss — route to the VLM (with fallback cascade), then persist + cache.
    result = await get_vlm_router().answer(data, question, labels)
    latency = int((time.perf_counter() - start) * 1000)

    await crud.create_history(
        session,
        user_id=user.id,
        question=question,
        answer=result.answer,
        provider=result.provider,
        latency_ms=latency,
        cache_hit=False,
    )
    await cache.set(
        cache_key,
        json.dumps({"answer": result.answer, "provider": result.provider}),
        ttl=settings.cache_ttl_seconds,
    )

    return QaResponse(
        answer=result.answer,
        latency_ms=latency,
        provider=result.provider,
        cached=False,
    )
