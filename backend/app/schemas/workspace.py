from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class WorkspaceCreate(BaseModel):
    name: str


class WorkspaceResponse(BaseModel):
    id: UUID
    name: str
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
