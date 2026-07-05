from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, history, places, qa
from app.config import settings
from app.core.logging import logger
from app.db import crud
from app.db.session import init_db, SessionLocal


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting %s", settings.app_name)
    await init_db()
    async with SessionLocal() as session:
        await crud.seed_places(session)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

# Dev CORS: the Flutter app talks to this from a device/emulator. Tighten the
# allowed origins for production (§10.1 — put a reverse proxy in front).
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(qa.router)
app.include_router(history.router)
app.include_router(places.router)


@app.get("/health", tags=["meta"])
async def health() -> dict:
    return {"status": "ok", "vlm_provider": settings.vlm_provider}
