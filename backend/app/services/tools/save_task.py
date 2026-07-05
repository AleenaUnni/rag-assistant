import uuid
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task


async def handle_save_task(
    session: AsyncSession,
    workspace_id: uuid.UUID,
    arguments: dict,
) -> dict:
    title = arguments.get("title", "").strip()
    description = arguments.get("description", "").strip()

    if not title:
        return {"error": "Title is required", "status": "invalid_args"}

    task = Task(
        id=uuid.uuid4(),
        workspace_id=workspace_id,
        title=title,
        description=description,
    )
    session.add(task)
    await session.flush()

    return {
        "status": "success",
        "task_id": str(task.id),
        "title": title,
        "description": description,
        "message": f'Task "{title}" has been saved.',
    }
