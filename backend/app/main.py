from __future__ import annotations
import os
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api import (
    alerts_router,
    assessments_router,
    assistant_router,
    crew_members_router,
    crews_router,
    guidance_router,
    health_router,
    missions_router,
    notifications_router,
    scenarios_router,
    telemetry_router,
)
from app.core.config import settings
from app.core.lifespan import lifespan

app = FastAPI(
    title="A.S.T.R.A. API",
    version="1.0.0",
    description="Backend services for A.S.T.R.A. (Autonomous Spaceflight Telehealth & Readiness Assistant) - NASA Space Apps Challenge 2026.",
    lifespan=lifespan,
)

# Configure CORS
origins = settings.CORS_ORIGINS if isinstance(settings.CORS_ORIGINS, list) else [settings.CORS_ORIGINS]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"^https://.*\.onrender\.com$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(health_router)
app.include_router(missions_router)
app.include_router(crews_router)
app.include_router(crew_members_router)
app.include_router(guidance_router)
app.include_router(assessments_router)
app.include_router(alerts_router)
app.include_router(notifications_router)
app.include_router(assistant_router)
app.include_router(scenarios_router)
app.include_router(telemetry_router)


# RFC 7807 Exception Handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "type": f"https://httpstatuses.io/{exc.status_code}",
            "title": exc.detail if isinstance(exc.detail, str) else "HTTP Error",
            "status": exc.status_code,
            "detail": exc.detail,
            "instance": str(request.url),
        },
        headers={"Content-Type": "application/problem+json"},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "type": "https://httpstatuses.io/422",
            "title": "Unprocessable Entity",
            "status": status.HTTP_422_UNPROCESSABLE_ENTITY,
            "detail": exc.errors(),
            "instance": str(request.url),
        },
        headers={"Content-Type": "application/problem+json"},
    )


@app.get("/")
async def root():
    return {
        "service": "crew-mission-health-backend",
        "docs_url": "/docs",
        "health_probe": "/healthz",
        "readiness_probe": "/readyz",
    }

