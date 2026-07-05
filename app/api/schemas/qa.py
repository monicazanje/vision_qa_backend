from datetime import datetime

from pydantic import BaseModel


class QaResponse(BaseModel):
    """Response for POST /qa/ask (doc §8.2)."""

    answer: str
    latency_ms: int
    provider: str
    cached: bool


class HistoryItem(BaseModel):
    """One row from GET /history."""

    id: str
    question: str
    answer: str
    provider: str
    latency_ms: int
    cache_hit: bool
    created_at: datetime
