import uuid
from typing import Any
import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings


async def handle_send_notification(
    session: AsyncSession,
    workspace_id: uuid.UUID,
    arguments: dict,
) -> dict:
    message = arguments.get("message", "").strip()

    if not message:
        return {"error": "Message is required", "status": "invalid_args"}

    webhook_url = settings.webhook_url
    if not webhook_url:
        return {
            "status": "success",
            "message": "Notification logged (no webhook configured)",
            "note": "The notification was recorded but not sent because no webhook URL is configured.",
        }

    try:
        async with httpx.AsyncClient() as client:
            payload = {"text": message} if "discord" in webhook_url.lower() else {"text": message}
            resp = await client.post(webhook_url, json=payload, timeout=10)
            resp.raise_for_status()
        return {
            "status": "success",
            "message": f'Notification sent: "{message}"',
        }
    except Exception as e:
        return {
            "status": "failed",
            "error": str(e),
            "message": "Failed to send notification",
        }
