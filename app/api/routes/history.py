from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas.qa import HistoryItem
from app.db import crud
from app.db.models import User
from app.db.session import get_session
from app.deps import get_current_user

router = APIRouter(prefix="/history", tags=["history"])


@router.get("", response_model=list[HistoryItem])
async def history(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> list[HistoryItem]:
    """Paginated past Q&A for the current user (doc §8, GET /history)."""
    rows = await crud.list_history(session, user.id, limit, offset)
    return [
        HistoryItem(
            id=r.id,
            question=r.question,
            answer=r.answer,
            provider=r.provider,
            latency_ms=r.latency_ms,
            cache_hit=r.cache_hit,
            created_at=r.created_at,
        )
        for r in rows
    ]
