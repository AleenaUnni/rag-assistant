import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.user import User
from app.models.workspace import Workspace
from app.models.tool import ToolCall
from app.schemas.tool import ToolCallResponse

router = APIRouter(prefix="/workspaces/{workspace_id}/tools", tags=["tools"])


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


@router.get("", response_model=list[ToolCallResponse])
async def list_tool_calls(
    workspace_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    await _verify_workspace_access(workspace_id, user, session)
    result = await session.execute(
        select(ToolCall)
        .where(ToolCall.workspace_id == workspace_id)
        .order_by(ToolCall.created_at.desc())
        .limit(100)
    )
    return result.scalars().all()
