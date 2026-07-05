from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class DocumentResponse(BaseModel):
    id: UUID
    workspace_id: UUID
    filename: str
    status: str
    uploaded_at: datetime | None = None

    model_config = {"from_attributes": True}


class ChunkResponse(BaseModel):
    id: UUID
    content: str
    chunk_index: int
    meta: dict

    model_config = {"from_attributes": True}


class DocumentWithChunks(DocumentResponse):
    chunks: list[ChunkResponse] = []
