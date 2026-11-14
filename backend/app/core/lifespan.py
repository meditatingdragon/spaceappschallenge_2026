from __future__ import annotations
from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlalchemy import text
from app.core.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Verify DB connection
    async with engine.begin() as conn:
        await conn.execute(text("SELECT 1"))
    yield
    # Shutdown: Dispose DB connection pool
    await engine.dispose()

