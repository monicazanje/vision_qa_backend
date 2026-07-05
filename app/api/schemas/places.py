from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel

# The visit states the Flutter client sends/expects (VisitStatus.wire).
VisitStatusLiteral = Literal["pending", "visited", "skipped"]


class PlaceOut(BaseModel):
    """One place returned by GET /places. Field names match the client's
    Place.fromJson (features/places/domain/place.dart)."""

    id: str
    name: str
    address: str
    latitude: float
    longitude: float
    category: Optional[str] = None
    notes: Optional[str] = None
    status: VisitStatusLiteral = "pending"
    visited_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


class PlacesResponse(BaseModel):
    """GET /places wrapper. The client accepts a bare array or {"places": [...]}."""

    places: list[PlaceOut]


class VisitUpdate(BaseModel):
    """Body of PATCH /places/{id}/visit."""

    status: VisitStatusLiteral
    notes: Optional[str] = None
