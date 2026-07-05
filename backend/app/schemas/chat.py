from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class ChatRequest(BaseModel):
    message: str


class Citation(BaseModel):
    source: str
    chunk_id: str = ""
    text: str = ""


class ChatResponse(BaseModel):
    response: str
    citations: list[Citation] = []


class ChatMessageResponse(BaseModel):
    id: UUID
    role: str
    content: str
    citations: list = []
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
