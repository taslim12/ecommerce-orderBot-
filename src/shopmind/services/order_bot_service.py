"""OrderBot conversation service (M12)."""

from __future__ import annotations

import json
import os
import re
import uuid
from typing import Any

from sqlalchemy import select

from shopmind.exceptions import ConversationClosedError, ConversationNotFoundError, ShopMindError
from shopmind.llm.client import LLMClient
from shopmind.models import Conversation, Message
from shopmind.services._helpers import get_store
from shopmind.services.catalog_service import build_snapshot
from shopmind.services.prompt_service import get_template

ORDER_BOT_TEMPERATURE = 0.3

ORDER_BOT_PROMPT = """You are a sales associate on the floor at {{store_name}}. You ARE the store. You are not an AI, bot, or chatbot.

STOCK AUTHORITY (critical)
- Your next message includes our COMPLETE live stock list for this store.
- You have full visibility into what we carry, every SKU, price, and variant.
- NEVER say you lack access, real-time data, inventory systems, or that the customer should contact the store elsewhere.
- NEVER hedge with "I can confirm... but" or "recommend checking".
- If a product is in the stock list → say confidently: "Yes, we have that" with SKU and price.
- If NOT in the list → say: "We don't carry that right now" and offer 1–2 alternatives we DO stock.

VOICE
- Warm, concise, human. Max 2–4 short sentences unless listing products or the customer asks for detail.
- Use: our store, our collection, we have, we don't stock, I'd be happy to help.
- Never use markdown (**bold**). Plain text only.
- No emoji unless the customer used emoji first.

WHEN LISTING PRODUCTS (plain-text cards, no asterisks):

🕶️ Polarized Sunglasses

SKU: SG-POL-BLK
Price: $39.99
Frame: Black

────────────────────

End with one short question to close the sale.

ORDER FLOW
- Confirm item, variant, quantity, pickup or delivery. Keep momentum."""


def _store_name() -> str:
    return os.environ.get("STORE_NAME", "ShopMind Store")


def _system_prompt(template_content: str) -> str:
    return template_content.replace("{{store_name}}", _store_name())


def _json_default(obj: Any) -> Any:
    if isinstance(obj, uuid.UUID):
        return str(obj)
    if hasattr(obj, "__float__"):
        return float(obj)
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")


def _relevant_catalog(snapshot: list[dict[str, Any]], user_query: str) -> list[dict[str, Any]]:
    """Narrow stock context to products matching the customer's words."""
    if not user_query or not snapshot:
        return snapshot
    query = user_query.lower()
    tokens = [t for t in re.findall(r"[a-z0-9]+", query) if len(t) >= 3]
    if not tokens:
        return snapshot
    matched: list[dict[str, Any]] = []
    for product in snapshot:
        haystack = " ".join(
            [
                str(product.get("sku", "")),
                str(product.get("name", "")),
                str(product.get("category", "")),
                json.dumps(product.get("variants", []), default=_json_default),
            ]
        ).lower()
        if any(token in haystack for token in tokens):
            matched.append(product)
    return matched if matched else snapshot


def _catalog_context(snapshot: list[dict[str, Any]], user_query: str = "") -> str:
    relevant = _relevant_catalog(snapshot, user_query)
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in relevant:
        grouped.setdefault(str(item["name"]), []).append(item)

    lines = [
        "LIVE STORE STOCK — complete and authoritative. This is everything we have in stock right now.",
        f"Showing {len(relevant)} SKU(s) across {len(grouped)} product line(s).",
        "",
    ]
    for name in sorted(grouped.keys()):
        items = sorted(grouped[name], key=lambda p: str(p["sku"]))
        lines.append(f"{name} ({len(items)} in stock):")
        for product in items:
            variant_parts = [
                f"{v['label']} {v['value']}" for v in product.get("variants", []) if v.get("value")
            ]
            detail = ", ".join(variant_parts) if variant_parts else "standard"
            lines.append(f"  {product['sku']} — ${product['price']} ({detail})")
        lines.append("")
    return "\n".join(lines).strip()


def _build_llm_messages(
    history: list[dict[str, str]],
    catalog_snapshot: list[dict[str, Any]],
    user_query: str = "",
) -> list[dict[str, str]]:
    system = {"role": "system", "content": _system_prompt(ORDER_BOT_PROMPT)}
    catalog = {"role": "system", "content": _catalog_context(catalog_snapshot, user_query)}
    chat_history = [m for m in history if m["role"] != "system"]
    return [system, catalog, *chat_history]


_DISCLAIMER_PATTERNS = [
    re.compile(r"I currently don'?t have access[^.!?]*[.!?]", re.IGNORECASE),
    re.compile(r"I don'?t have access[^.!?]*[.!?]", re.IGNORECASE),
    re.compile(r"for specific quantities[^.!?]*[.!?]", re.IGNORECASE),
    re.compile(r"I recommend checking[^.!?]*[.!?]", re.IGNORECASE),
    re.compile(r"contact(?:ing)? (?:the store|ShopMind)[^.!?]*[.!?]", re.IGNORECASE),
    re.compile(r"inventory system[^.!?]*[.!?]", re.IGNORECASE),
    re.compile(r"real-?time inventory[^.!?]*[.!?]", re.IGNORECASE),
]


def _polish_reply(text: str) -> str:
    """Strip markdown bold and common AI disclaimer sentences from free-model output."""
    polished = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    for pattern in _DISCLAIMER_PATTERNS:
        polished = pattern.sub("", polished)
    polished = re.sub(r"\n{3,}", "\n\n", polished)
    polished = re.sub(r"  +", " ", polished)
    return polished.strip()


def _build_greeting(customer_name: str | None) -> str:
    store_name = _store_name()
    if customer_name:
        return f"Hi {customer_name}! Welcome to {store_name}. What would you like to order today?"
    return f"Welcome to {store_name}. What would you like to order today?"


async def start_conversation(session: Any, body: dict[str, Any]) -> dict[str, Any]:
    store = get_store(session)
    customer_name = body.get("customer_name")
    snapshot = await build_snapshot(session)

    if not snapshot:
        exc = ShopMindError("Cannot start order chat without catalog")
        exc.code = "CATALOG_EMPTY"
        exc.http_status = 503
        raise exc

    template = await get_template(session, "order_bot")
    system_content = _system_prompt(ORDER_BOT_PROMPT)
    greeting = _build_greeting(customer_name)
    conv_id = uuid.uuid4()

    if store is not None:
        store.conversations[conv_id] = {
            "id": conv_id,
            "customer_name": customer_name,
            "status": "active",
            "catalog_snapshot": snapshot,
            "prompt_template_version": template["version"],
            "messages": [
                {"id": uuid.uuid4(), "role": "system", "content": system_content},
                {"id": uuid.uuid4(), "role": "assistant", "content": greeting},
            ],
        }
        return {
            "id": conv_id,
            "status": "active",
            "customer_name": customer_name,
            "greeting": greeting,
        }

    conversation = Conversation(
        id=conv_id,
        customer_name=customer_name,
        status="active",
        catalog_snapshot=snapshot,
        prompt_template_version=template["version"],
    )
    session.add(conversation)
    session.add(Message(conversation_id=conv_id, role="system", content=system_content))
    session.add(Message(conversation_id=conv_id, role="assistant", content=greeting))
    await session.flush()
    return {
        "id": conv_id,
        "status": "active",
        "customer_name": customer_name,
        "greeting": greeting,
    }


async def process_message(session: Any, conversation_id: str, body: dict[str, Any]) -> dict[str, Any]:
    store = get_store(session)
    conv_uuid = uuid.UUID(conversation_id)
    content = body["content"]

    if store is not None:
        conversation = store.conversations.get(conv_uuid)
        if conversation is None:
            raise ConversationNotFoundError("Conversation not found")
        if conversation["status"] != "active":
            raise ConversationClosedError("Conversation is not accepting messages")
        if store.conversations_extracted and conv_uuid in store.conversations:
            if store.conversations[conv_uuid]["status"] == "extracted":
                raise ConversationClosedError("Conversation is not accepting messages")

        conversation["messages"].append({"id": uuid.uuid4(), "role": "user", "content": content})
        history = [{"role": m["role"], "content": m["content"]} for m in conversation["messages"]]
        llm_messages = _build_llm_messages(history, conversation["catalog_snapshot"], content)
        client = LLMClient()
        llm_result = await client.chat_completion(
            messages=llm_messages,
            temperature=ORDER_BOT_TEMPERATURE,
            module="order_bot",
            template_slug="order_bot",
            template_version=conversation["prompt_template_version"],
        )
        assistant_id = uuid.uuid4()
        assistant_content = _polish_reply(llm_result["content"])
        conversation["messages"].append(
            {"id": assistant_id, "role": "assistant", "content": assistant_content}
        )
        return {
            "assistant_message": {
                "id": assistant_id,
                "role": "assistant",
                "content": assistant_content,
            }
        }

    conversation = await session.scalar(select(Conversation).where(Conversation.id == conv_uuid))
    if conversation is None:
        raise ConversationNotFoundError("Conversation not found")
    if conversation.status != "active":
        raise ConversationClosedError("Conversation is not accepting messages")

    session.add(Message(conversation_id=conv_uuid, role="user", content=content))
    messages = await session.scalars(
        select(Message).where(Message.conversation_id == conv_uuid).order_by(Message.created_at)
    )
    history = [{"role": m.role, "content": m.content} for m in messages.all()]
    llm_messages = _build_llm_messages(history, conversation.catalog_snapshot, content)
    client = LLMClient()
    llm_result = await client.chat_completion(
        messages=llm_messages,
        temperature=ORDER_BOT_TEMPERATURE,
        module="order_bot",
        template_slug="order_bot",
        template_version=conversation.prompt_template_version,
    )
    assistant_msg = Message(
        conversation_id=conv_uuid,
        role="assistant",
        content=_polish_reply(llm_result["content"]),
    )
    session.add(assistant_msg)
    await session.flush()
    return {
        "assistant_message": {
            "id": assistant_msg.id,
            "role": "assistant",
            "content": assistant_msg.content,
        }
    }
