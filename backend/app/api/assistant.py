from __future__ import annotations
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.assistant import AssistantTurn
from app.schemas.assistant import (
    AssistantChatRequest,
    AssistantChatResponse,
    AssistantTurnRead,
    ProactivePromptRead,
)
from app.assistant.dialogue_engine import generate_assistant_response
from app.assistant.prompt_engine import evaluate_proactive_prompts
from app.services.roster_service import get_crew_member_by_id

router = APIRouter(prefix="/api/assistant", tags=["AI Assistant"])


@router.post("/chat", response_model=AssistantChatResponse, status_code=status.HTTP_200_OK)
async def api_assistant_chat(
    payload: AssistantChatRequest,
    db: AsyncSession = Depends(get_db),
) -> AssistantChatResponse:
    return await generate_assistant_response(db, payload)


@router.get("/prompts/{crew_member_id}", response_model=List[ProactivePromptRead], status_code=status.HTTP_200_OK)
async def api_get_prompts(
    crew_member_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> List[ProactivePromptRead]:
    return await evaluate_proactive_prompts(db, crew_member_id)


@router.get("/history/{crew_member_id}", response_model=List[AssistantTurnRead], status_code=status.HTTP_200_OK)
async def api_get_history(
    crew_member_id: UUID,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
) -> List[AssistantTurnRead]:
    await get_crew_member_by_id(db, crew_member_id)
    query = (
        select(AssistantTurn)
        .where(AssistantTurn.crew_member_id == crew_member_id)
        .order_by(AssistantTurn.created_at.asc())
        .limit(limit)
    )
    res = await db.execute(query)
    turns = list(res.scalars().all())
    return [AssistantTurnRead.model_validate(t) for t in turns]

