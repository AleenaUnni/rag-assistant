import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.user import User
from app.models.workspace import Workspace
from app.models.task import Task
from pydantic import BaseModel

router = APIRouter(prefix="/workspaces/{workspace_id}/tasks", tags=["tasks"])


async def _verify_workspace_access(
    workspace_id: uuid.UUID,
    user: User,
    session: AsyncSession,
) -> Workspace:
    result = await session.execute(
        select(Workspace).where(Workspace.id == workspace_id, Workspace.owner_id == user.id)
    )
    workspace = result.scalar_one_or_none()
    if not workspace:
        raise HTTPException(status_code=404, detail="Workspace not found")
    return workspace


class TaskResponse(BaseModel):
    id: uuid.UUID
    title: str
    description: str
    completed: bool

    model_config = {"from_attributes": True}


@router.get("", response_model=list[TaskResponse])
async def list_tasks(
    workspace_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    await _verify_workspace_access(workspace_id, user, session)
    result = await session.execute(
        select(Task)
        .where(Task.workspace_id == workspace_id)
        .order_by(Task.created_at.desc())
        .limit(100)
    )
    return result.scalars().all()
