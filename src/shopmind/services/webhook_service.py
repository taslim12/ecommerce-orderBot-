"""Webhook dispatcher (M11 / SVC-02)."""

from __future__ import annotations

import hashlib
import hmac
import json
import os
from typing import Any
from uuid import UUID

import httpx

from shopmind.exceptions import ShopMindError


async def dispatch_order_created(payload: dict[str, Any], order_id: UUID) -> dict[str, str]:
    webhook_url = os.environ.get("WEBHOOK_URL", "")
    webhook_secret = os.environ.get("WEBHOOK_SECRET", "")

    if not webhook_url:
        return {"status": "skipped"}

    body = json.dumps({"order_id": str(order_id), "payload": payload}, default=str)
    signature = hmac.new(
        webhook_secret.encode("utf-8"),
        body.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    headers = {
        "Content-Type": "application/json",
        "X-ShopMind-Signature": signature,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(webhook_url, content=body, headers=headers)
    except httpx.HTTPError as exc:
        raise ShopMindError("Webhook delivery failed", detail={"error": str(exc)}) from exc

    if response.status_code >= 500:
        raise ShopMindError(
            "Webhook delivery failed",
            detail={"status_code": response.status_code},
        )
    return {"status": "sent"}
