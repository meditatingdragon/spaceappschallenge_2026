from __future__ import annotations
from app.api.health import router as health_router
from app.api.missions import router as missions_router
from app.api.crews import router as crews_router
from app.api.crew_members import router as crew_members_router
from app.api.assessments import router as assessments_router
from app.api.alerts import router as alerts_router
from app.api.notifications import router as notifications_router
from app.api.assistant import router as assistant_router
from app.api.scenarios import router as scenarios_router
from app.api.guidance import router as guidance_router
from app.api.telemetry import router as telemetry_router

__all__ = [
    "health_router",
    "missions_router",
    "crews_router",
    "crew_members_router",
    "assessments_router",
    "alerts_router",
    "notifications_router",
    "assistant_router",
    "scenarios_router",
    "guidance_router",
    "telemetry_router",
]

