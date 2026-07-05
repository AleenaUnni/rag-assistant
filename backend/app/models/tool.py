import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import enum

from app.core.base import Base


class ToolCallStatus(str, enum.Enum):
    success = "success"
    failed = "failed"
    invalid_args = "invalid_args"


class ToolCall(Base):
    __tablename__ = "tool_calls"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=False, index=True)
    message_id = Column(UUID(as_uuid=True), nullable=True)
    tool_name = Column(String(100), nullable=False)
    arguments = Column(JSONB, default=dict)
    result = Column(JSONB, default=dict)
    status = Column(Enum(ToolCallStatus), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    workspace = relationship("Workspace", back_populates="tool_calls")
