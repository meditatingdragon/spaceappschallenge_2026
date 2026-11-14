from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class HealthCheckResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: str
    service: str
    timestamp: datetime


class ReadinessCheckResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: str
    database: str
    migration_revision: str


class ErrorProblemDetail(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: str
    title: str
    status: int
    detail: str
    instance: Optional[str] = None

