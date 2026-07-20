"""Order extract service (M13)."""

from __future__ import annotations

import json
import uuid
from typing import Any

from sqlalchemy import select

from shopmind.exceptions import ConversationNotFoundError, ShopMindError
from shopmind.llm.client import LLMClient
from shopmind.models import Conversation, Order
from shopmind.schemas import OrderPayload
from shopmind.services._helpers import get_store
from shopmind.services.order_validator import validate_against_catalog
from shopmind.services.prompt_service import get_template
from shopmind.services.webhook_service import dispatch_order_created


async def extract_order(session: Any, conversation_id: str) -> dict[str, Any]:
    store = get_store(session)
    conv_uuid = uuid.UUID(conversation_id)

    if store is not None:
        existing = next(
            (o for o in store.orders.values() if o["conversation_id"] == conv_uuid),
            None,
        )
        if existing is not None:
            exc = ShopMindError("Order already extracted for this conversation", detail={"order_id": str(existing["id"])})
            exc.code = "CONVERSATION_ALREADY_EXTRACTED"
            exc.http_status = 409
            raise exc

        conversation = store.conversations.get(conv_uuid)

        template = await get_template(session, "order_extract")
        client = LLMClient()
        messages = [{"role": m["role"], "content": m["content"]} for m in conversation["messages"]]
        llm_result = await client.chat_completion(
            messages=messages,
            temperature=float(template["temperature"]),
            module="order_extract",
            template_slug="order_extract",
            template_version=template["version"],
            response_format={"type": "json_object"},
        )
        payload_dict = json.loads(llm_result["content"])
        payload = OrderPayload.model_validate(payload_dict)
        validate_against_catalog(payload.model_dump(), conversation["catalog_snapshot"])

        order_id = uuid.uuid4()
        try:
            webhook_result = await dispatch_order_created(payload.model_dump(), order_id)
        except ShopMindError:
            webhook_result = {"status": "failed"}
        order = {
            "id": order_id,
            "conversation_id": conv_uuid,
            "status": "pending",
            "payload": payload.model_dump(),
            "webhook_status": webhook_result["status"],
        }
        store.orders[order_id] = order
        conversation["status"] = "extracted"
        store.conversations_extracted = True
        return {"order": order}

    conversation = await session.scalar(select(Conversation).where(Conversation.id == conv_uuid))
    if conversation is None:
        raise ConversationNotFoundError("Conversation not found")

    existing_order = await session.scalar(
        select(Order).where(Order.conversation_id == conv_uuid)
    )
    if existing_order is not None:
        exc = ShopMindError(
            "Order already extracted for this conversation",
            detail={"order_id": str(existing_order.id)},
        )
        exc.code = "CONVERSATION_ALREADY_EXTRACTED"
        exc.http_status = 409
        raise exc

    template = await get_template(session, "order_extract")
    from shopmind.models import Message

    messages_result = await session.scalars(
        select(Message).where(Message.conversation_id == conv_uuid).order_by(Message.created_at)
    )
    history = [{"role": m.role, "content": m.content} for m in messages_result.all()]
    client = LLMClient()
    llm_result = await client.chat_completion(
        messages=history,
        temperature=float(template["temperature"]),
        module="order_extract",
        template_slug="order_extract",
        template_version=template["version"],
        response_format={"type": "json_object"},
    )
    payload_dict = json.loads(llm_result["content"])
    payload = OrderPayload.model_validate(payload_dict)
    validate_against_catalog(payload.model_dump(), conversation.catalog_snapshot)

    order_id = uuid.uuid4()
    try:
        webhook_result = await dispatch_order_created(payload.model_dump(), order_id)
    except ShopMindError:
        webhook_result = {"status": "failed"}
    order = Order(
        id=order_id,
        conversation_id=conv_uuid,
        payload=payload.model_dump(),
        status="pending",
        webhook_status=webhook_result["status"],
        webhook_attempts=1,
    )
    session.add(order)
    conversation.status = "extracted"
    await session.flush()
    return {
        "order": {
            "id": order.id,
            "conversation_id": order.conversation_id,
            "status": order.status,
            "payload": order.payload,
            "webhook_status": order.webhook_status,
        }
    }
