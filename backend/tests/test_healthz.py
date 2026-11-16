from __future__ import annotations
import pytest
from httpx import AsyncClient
from app.core.database import get_db
from app.main import app as fastapi_app


@pytest.mark.asyncio
async def test_healthz(client: AsyncClient):
    response = await client.get("/healthz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "crew-health-backend"
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_readyz_success(client: AsyncClient):
    response = await client.get("/readyz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"
    assert data["database"] == "connected"
    assert data["migration_revision"] == "head"


@pytest.mark.asyncio
async def test_readyz_database_failure(client: AsyncClient):
    class BrokenSession:
        async def execute(self, *args, **kwargs):
            raise RuntimeError("Database connection timed out")

    async def broken_db():
        yield BrokenSession()

    fastapi_app.dependency_overrides[get_db] = broken_db
    try:
        response = await client.get("/readyz")
        assert response.status_code == 503
        data = response.json()
        assert "Database connectivity failure" in data["detail"]
    finally:
        fastapi_app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_cors_headers(client: AsyncClient):
    headers = {
        "Origin": "http://localhost:3000",
        "Access-Control-Request-Method": "POST",
    }
    response = await client.options("/api/missions", headers=headers)
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:3000"


def test_app_metadata():
    assert fastapi_app.title == "A.S.T.R.A. API"
    assert "A.S.T.R.A." in fastapi_app.description
    assert "Autonomous Spaceflight Telehealth & Readiness Assistant" in fastapi_app.description

