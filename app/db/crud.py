from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Place, QaHistory, User


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    result = await session.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def create_user(session: AsyncSession, email: str, hashed_password: str) -> User:
    user = User(email=email, hashed_password=hashed_password)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def create_history(
    session: AsyncSession,
    *,
    user_id: str,
    question: str,
    answer: str,
    provider: str,
    latency_ms: int,
    cache_hit: bool,
) -> QaHistory:
    row = QaHistory(
        user_id=user_id,
        question=question,
        answer=answer,
        provider=provider,
        latency_ms=latency_ms,
        cache_hit=cache_hit,
    )
    session.add(row)
    await session.commit()
    return row


async def list_history(
    session: AsyncSession, user_id: str, limit: int, offset: int
) -> list[QaHistory]:
    result = await session.execute(
        select(QaHistory)
        .where(QaHistory.user_id == user_id)
        .order_by(QaHistory.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(result.scalars().all())


# --- Places (field-visit feature) ---------------------------------------

# Seed list mirrors the Flutter client's sample_places.dart so the app's
# offline demo IDs (e.g. "sample-hinjewadi") resolve to real backend rows and
# visit updates sync instead of 404-ing.
_SAMPLE_PLACES = [
    dict(id="sample-shivajinagar", name="Shivajinagar Office",
         address="Shivajinagar, Pune", latitude=18.5308, longitude=73.8475,
         category="Office"),
    dict(id="sample-hinjewadi", name="Hinjewadi IT Park",
         address="Phase 1, Hinjewadi, Pune", latitude=18.5913, longitude=73.7389,
         category="Client"),
    dict(id="sample-koregaon", name="Koregaon Park Store",
         address="North Main Rd, Koregaon Park, Pune", latitude=18.5362,
         longitude=73.8939, category="Retailer"),
    dict(id="sample-vimannagar", name="Viman Nagar Clinic",
         address="Viman Nagar, Pune", latitude=18.5679, longitude=73.9143,
         category="Clinic"),
    dict(id="sample-kothrud", name="Kothrud Branch",
         address="Kothrud, Pune", latitude=18.5074, longitude=73.8077,
         category="Office"),
    dict(id="sample-hadapsar", name="Hadapsar Warehouse",
         address="Hadapsar, Pune", latitude=18.5089, longitude=73.9260,
         category="Site"),
]


async def seed_places(session: AsyncSession) -> None:
    """Populate the places table with demo data on first run (empty table only)."""
    count = await session.scalar(select(func.count()).select_from(Place))
    if count:
        return
    session.add_all(Place(**p) for p in _SAMPLE_PLACES)
    await session.commit()


async def list_places(session: AsyncSession) -> list[Place]:
    result = await session.execute(select(Place).order_by(Place.name))
    return list(result.scalars().all())


async def get_place(session: AsyncSession, place_id: str) -> Place | None:
    return await session.get(Place, place_id)


async def update_place_visit(
    session: AsyncSession,
    place: Place,
    *,
    status: str,
    notes: str | None,
) -> Place:
    place.status = status
    if notes is not None:
        place.notes = notes
    place.visited_at = datetime.now(timezone.utc) if status == "visited" else None
    await session.commit()
    await session.refresh(place)
    return place
