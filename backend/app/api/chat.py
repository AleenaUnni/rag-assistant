import json
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sse_starlette.sse import EventSourceResponse

from app.core.database import get_session
from app.core.security import get_current_user
from app.models.user import User
from app.models.workspace import Workspace
from app.models.chat import ChatMessage, MessageRole
from app.models.tool import ToolCall, ToolCallStatus
from app.schemas.chat import ChatRequest, ChatMessageResponse
from app.services.retrieval import retrieve_chunks
from app.services.llm import (
    build_grounded_prompt,
    generate_response,
    continue_with_tool_result,
    get_client,
)
from app.services.tools.registry import execute_tool, TOOL_SCHEMA_NAMES

router = APIRouter(prefix="/workspaces/{workspace_id}/chat", tags=["chat"])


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


@router.get("", response_model=list[ChatMessageResponse])
async def get_chat_history(
    workspace_id: uuid.UUID,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    await _verify_workspace_access(workspace_id, user, session)
    result = await session.execute(
        select(ChatMessage)
        .where(ChatMessage.workspace_id == workspace_id)
        .order_by(ChatMessage.created_at)
        .limit(100)
    )
    return result.scalars().all()


@router.post("")
async def chat(
    workspace_id: uuid.UUID,
    req: ChatRequest,
    user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
):
    await _verify_workspace_access(workspace_id, user, session)

    # Save user message
    user_msg = ChatMessage(
        id=uuid.uuid4(),
        workspace_id=workspace_id,
        role=MessageRole.user,
        content=req.message,
    )
    session.add(user_msg)
    await session.flush()

    # Retrieve relevant chunks (workspace-scoped)
    chunks = await retrieve_chunks(session, workspace_id, req.message)

    # Check if LLM is configured
    llm_available = get_client() is not None

    if not llm_available:
        # Return a simple response based on retrieved chunks
        if chunks:
            context_parts = [c["content"][:300] for c in chunks[:3]]
            context_summary = "\n\n".join(context_parts)
            stream_content = f"I found these relevant passages from your documents:\n\n{context_summary}\n\nPlease set a valid GEMINI_API_KEY to enable full AI-powered answers."
        else:
            stream_content = "I don't have enough information in my documents to answer this question."

        citations = []
        for c in chunks[:3]:
            source = c["meta"].get("source_doc_name", "unknown")
            citations.append({
                "source": source,
                "chunk_id": c["id"],
                "text": c["content"][:200],
            })

        assistant_msg = ChatMessage(
            id=uuid.uuid4(),
            workspace_id=workspace_id,
            role=MessageRole.assistant,
            content=stream_content,
            citations=citations,
        )
        session.add(assistant_msg)
        await session.flush()

        return {
            "response": stream_content,
            "citations": citations,
        }

    # Build the grounded prompt
    system_prompt = build_grounded_prompt(chunks)

    # Get chat history
    history_result = await session.execute(
        select(ChatMessage)
        .where(ChatMessage.workspace_id == workspace_id)
        .where(ChatMessage.role.in_([MessageRole.user, MessageRole.assistant]))
        .order_by(ChatMessage.created_at)
        .limit(20)
    )
    history = [
        {"role": msg.role.value, "content": msg.content}
        for msg in history_result.scalars().all()
    ]

    # Generate initial response
    try:
        response = await generate_response(system_prompt, history, req.message)
    except Exception as e:
        assistant_msg = ChatMessage(
            id=uuid.uuid4(),
            workspace_id=workspace_id,
            role=MessageRole.assistant,
            content=f"I encountered an error generating a response: {str(e)}",
            citations=[],
        )
        session.add(assistant_msg)
        await session.flush()
        return {
            "response": f"I encountered an error: {str(e)[:200]}",
            "citations": [],
        }

    stream_content = ""
    citations = []
    tool_call_parts = []

    if response.candidates and response.candidates[0].content.parts:
        for part in response.candidates[0].content.parts:
            if hasattr(part, "function_call") and part.function_call:
                tool_call_parts.append({
                    "name": part.function_call.name,
                    "args": {k: v for k, v in part.function_call.args.items()},
                })
            elif hasattr(part, "text") and part.text:
                stream_content += part.text

    # Handle tool calls
    max_tool_rounds = 5
    tool_round = 0

    while tool_call_parts and tool_round < max_tool_rounds:
        tool_round += 1
        tool_results = []

        for tc in tool_call_parts:
            tool_name = tc["name"]
            arguments = tc["args"]

            if tool_name not in TOOL_SCHEMA_NAMES:
                result_data = {"error": f"Unknown tool: {tool_name}", "status": "invalid_args"}
                tcall = ToolCall(
                    id=uuid.uuid4(),
                    workspace_id=workspace_id,
                    message_id=user_msg.id,
                    tool_name=tool_name,
                    arguments=arguments,
                    result=result_data,
                    status=ToolCallStatus.invalid_args,
                )
                session.add(tcall)
                await session.flush()
                tool_results.append({"name": tool_name, "result": result_data})
                continue

            result_data = await execute_tool(session, workspace_id, tool_name, arguments)

            status_val = ToolCallStatus.success if result_data.get("status") == "success" else ToolCallStatus.failed
            if "error" in result_data:
                status_val = ToolCallStatus.failed if result_data.get("status") != "invalid_args" else ToolCallStatus.invalid_args

            tcall = ToolCall(
                id=uuid.uuid4(),
                workspace_id=workspace_id,
                message_id=user_msg.id,
                tool_name=tool_name,
                arguments=arguments,
                result=result_data,
                status=status_val,
            )
            session.add(tcall)
            await session.flush()

            tool_results.append({"name": tool_name, "result": result_data})

        # Continue conversation with tool results
        try:
            response = await continue_with_tool_result(
                system_prompt, history, tool_call_parts, tool_results
            )
        except Exception as e:
            stream_content += f"\n\n[Tool call error: {str(e)[:100]}]"
            break

        tool_call_parts = []
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if hasattr(part, "function_call") and part.function_call:
                    tool_call_parts.append({
                        "name": part.function_call.name,
                        "args": {k: v for k, v in part.function_call.args.items()},
                    })
                elif hasattr(part, "text") and part.text:
                    stream_content += part.text

    if not stream_content.strip():
        if chunks:
            stream_content = "I found relevant documents but couldn't generate a proper answer. Please try rephrasing your question."
        else:
            stream_content = "I don't have enough information in my documents to answer this question."

    # Build citations from chunks
    for c in chunks[:3]:
        source = c["meta"].get("source_doc_name", "unknown")
        citations.append({
            "source": source,
            "chunk_id": c["id"],
            "text": c["content"][:200],
        })

    # Save assistant message
    assistant_msg = ChatMessage(
        id=uuid.uuid4(),
        workspace_id=workspace_id,
        role=MessageRole.assistant,
        content=stream_content,
        citations=citations,
    )
    session.add(assistant_msg)
    await session.flush()

    return {
        "response": stream_content,
        "citations": citations,
    }
