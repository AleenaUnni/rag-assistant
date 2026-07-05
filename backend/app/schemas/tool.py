from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class ToolCallResponse(BaseModel):
    id: UUID
    workspace_id: UUID
    tool_name: str
    arguments: dict
    result: dict
    status: str
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
