import uuid
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.tools.save_task import handle_save_task
from app.services.tools.send_notification import handle_send_notification

TOOL_HANDLERS = {
    "save_task": handle_save_task,
    "send_notification": handle_send_notification,
}

TOOL_SCHEMA_NAMES = {"save_task", "send_notification"}

TOOL_ARG_SCHEMAS = {
    "save_task": {
        "title": str,
        "description": str,
    },
    "send_notification": {
        "message": str,
    },
}


async def execute_tool(
    session: AsyncSession,
    workspace_id: uuid.UUID,
    tool_name: str,
    arguments: dict,
) -> dict:
    if tool_name not in TOOL_HANDLERS:
        return {"error": f"Unknown tool: {tool_name}", "status": "invalid_args"}

    handler = TOOL_HANDLERS[tool_name]
    return await handler(session, workspace_id, arguments)
