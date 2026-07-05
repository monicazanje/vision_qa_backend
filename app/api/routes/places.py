from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.schemas.places import PlaceOut, PlacesResponse, VisitUpdate
from app.db import crud
from app.db.models import User
from app.db.session import get_session
from app.deps import get_current_user

router = APIRouter(prefix="/places", tags=["places"])


@router.get("", response_model=PlacesResponse)
async def list_places(
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> PlacesResponse:
    """List field-visit places for the current user (GET /places)."""
    rows = await crud.list_places(session)
    return PlacesResponse(places=[PlaceOut.model_validate(r, from_attributes=True) for r in rows])


@router.patch("/{place_id}/visit", response_model=PlaceOut)
async def update_visit(
    place_id: str,
    body: VisitUpdate,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> PlaceOut:
    """Update a place's visit status/notes (PATCH /places/{id}/visit).

    Returns 404 for an unknown id — the client treats that as unsyncable and
    drops the queued change rather than retrying forever.
    """
    place = await crud.get_place(session, place_id)
    if place is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Place not found"
        )
    place = await crud.update_place_visit(
        session, place, status=body.status, notes=body.notes
    )
    return PlaceOut.model_validate(place, from_attributes=True)
