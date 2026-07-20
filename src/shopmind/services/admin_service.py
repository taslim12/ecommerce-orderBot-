"""Admin service helpers (M22)."""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import select

from shopmind.exceptions import ConversationNotFoundError, OrderNotFoundError
from shopmind.models import Conversation, LlmCallLog, Order
from shopmind.services._helpers import get_store


async def get_order_by_id(session: Any, order_id: str) -> dict[str, Any]:
    store = get_store(session)
    order_uuid = uuid.UUID(order_id)

    if store is not None:
        order = store.orders.get(order_uuid)
        if order is None:
            raise OrderNotFoundError("Order not found")
        return {
            "id": str(order["id"]),
            "conversation_id": str(order["conversation_id"]),
            "status": order["status"],
            "payload": order["payload"],
            "webhook_status": order["webhook_status"],
            "created_at": order.get("created_at"),
        }

    order = await session.scalar(select(Order).where(Order.id == order_uuid))
    if order is None:
        raise OrderNotFoundError("Order not found")
    return {
        "id": str(order.id),
        "conversation_id": str(order.conversation_id),
        "status": order.status,
        "payload": order.payload,
        "webhook_status": order.webhook_status,
        "created_at": order.created_at.isoformat() if order.created_at else None,
    }


async def list_llm_logs(session: Any) -> dict[str, Any]:
    store = get_store(session)
    if store is not None:
        logs = store.llm_logs
        return {"logs": logs, "total": len(logs)}

    result = await session.scalars(select(LlmCallLog).order_by(LlmCallLog.created_at.desc()))
    logs = result.all()
    return {
        "logs": [
            {
                "id": str(log.id),
                "module": log.module,
                "prompt_template_slug": log.prompt_template_slug,
                "template_version": log.template_version,
                "prompt_tokens": log.prompt_tokens,
                "completion_tokens": log.completion_tokens,
                "latency_ms": log.latency_ms,
            }
            for log in logs
        ],
        "total": len(logs),
    }


async def dashboard(session: Any) -> dict[str, Any]:
    store = get_store(session)
    if store is not None:
        return {
            "recent_conversations": [
                {"id": str(c["id"]), "status": c["status"]} for c in store.conversations.values()
            ],
            "recent_orders": [
                {"id": str(o["id"]), "status": o["status"]} for o in store.orders.values()
            ],
        }

    conversations = await session.scalars(
        select(Conversation).order_by(Conversation.created_at.desc()).limit(10)
    )
    orders = await session.scalars(select(Order).order_by(Order.created_at.desc()).limit(10))
    return {
        "recent_conversations": [
            {"id": str(c.id), "status": c.status} for c in conversations.all()
        ],
        "recent_orders": [{"id": str(o.id), "status": o.status} for o in orders.all()],
    }


async def close_conversation(session: Any, conversation_id: str) -> dict[str, Any]:
    store = get_store(session)
    conv_uuid = uuid.UUID(conversation_id)

    if store is not None:
        conversation = store.conversations.get(conv_uuid)
        if conversation is None:
            raise ConversationNotFoundError("Conversation not found")
        conversation["status"] = "completed"
        return {"id": str(conv_uuid), "status": "completed"}

    conversation = await session.scalar(select(Conversation).where(Conversation.id == conv_uuid))
    if conversation is None:
        raise ConversationNotFoundError("Conversation not found")
    conversation.status = "completed"
    await session.flush()
    return {"id": str(conversation.id), "status": "completed"}
