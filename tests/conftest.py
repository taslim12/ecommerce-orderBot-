"""Shared pytest fixtures aligned to blueprint §2 domain entities."""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

from tests.constants import (
    ADMIN_API_KEY,
    CONVERSATION_ID,
    ORDER_ID,
    PRODUCT_ID,
    STORE_NAME,
)
from tests.store_fixture import MemoryStore


@pytest.fixture
def admin_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {ADMIN_API_KEY}"}


@pytest.fixture
def sample_product_dict() -> dict[str, Any]:
    return {
        "id": str(PRODUCT_ID),
        "sku": "HD-BLU-M",
        "name": "Classic Blue Hoodie",
        "price": Decimal("49.99"),
        "variants": [{"label": "size", "value": "M"}, {"label": "color", "value": "Blue"}],
        "category": "apparel",
        "active": True,
    }


@pytest.fixture
def catalog_snapshot(sample_product_dict) -> list[dict[str, Any]]:
    return [sample_product_dict]


@pytest.fixture
def valid_order_payload_dict() -> dict[str, Any]:
    return {
        "customer_name": "Jordan Lee",
        "items": [
            {
                "sku": "HD-BLU-M",
                "name": "Classic Blue Hoodie",
                "variant": "Medium",
                "quantity": 1,
                "unit_price": 49.99,
            }
        ],
        "fulfillment": "delivery",
        "delivery_address": "12 Gulshan Ave, Dhaka",
        "subtotal": 49.99,
        "notes": "Leave at reception",
        "confidence": 0.94,
    }


def _configure_store_for_test(store: MemoryStore, test_name: str) -> None:
    if "F_09" in test_name or "empty_catalog" in test_name:
        store.empty_catalog = True
        store.conversations.clear()

    if "F_03" in test_name or "F_05" in test_name or "closed_conversation" in test_name:
        if CONVERSATION_ID in store.conversations:
            store.conversations[CONVERSATION_ID]["status"] = "extracted"
            store.conversations_extracted = True

    if "F_04" in test_name and "duplicate" in test_name:
        store.orders[ORDER_ID] = {
            "id": ORDER_ID,
            "conversation_id": CONVERSATION_ID,
            "status": "pending",
            "payload": {},
            "webhook_status": "sent",
        }

    if "count_mismatch" in test_name:
        store.force_analyze_mismatch = True

    if "API_05" in test_name or "get_order" in test_name:
        store.orders[ORDER_ID] = {
            "id": ORDER_ID,
            "conversation_id": CONVERSATION_ID,
            "status": "pending",
            "payload": {
                "customer_name": "Jordan Lee",
                "items": [
                    {
                        "sku": "HD-BLU-M",
                        "name": "Classic Blue Hoodie",
                        "variant": "Medium",
                        "quantity": 1,
                        "unit_price": 49.99,
                    }
                ],
                "fulfillment": "delivery",
                "delivery_address": "12 Gulshan Ave, Dhaka",
                "subtotal": 49.99,
                "notes": "Leave at reception",
                "confidence": 0.94,
            },
            "webhook_status": "sent",
            "created_at": datetime.now(timezone.utc).isoformat(),
        }


@pytest.fixture
def mock_session(request) -> MagicMock:
    store = MemoryStore()
    _configure_store_for_test(store, request.node.name)

    session = MagicMock()
    session.commit = AsyncMock()
    session.flush = AsyncMock()
    session.refresh = AsyncMock()
    session.execute = AsyncMock()
    session.scalar = AsyncMock()
    session.scalars = AsyncMock()
    session._store = store
    return session


@pytest.fixture
def client(mock_session) -> TestClient:
    from shopmind.db.session import get_session
    from shopmind.main import app

    async def _override_session():
        yield mock_session

    app.dependency_overrides[get_session] = _override_session
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def _env_admin_key(request, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ADMIN_API_KEY", ADMIN_API_KEY)
    monkeypatch.setenv("STORE_NAME", STORE_NAME)
    monkeypatch.setenv("WEBHOOK_URL", "https://hooks.example.com/orders")
    monkeypatch.setenv("WEBHOOK_SECRET", "test-webhook-secret")
    monkeypatch.setenv("LLM_MOCK", "true")
    if "F_06" in request.node.name:
        monkeypatch.setenv("LLM_MOCK", "false")
        monkeypatch.setenv("LLM_FORCE_FAIL", "true")

    if "F_10" not in request.node.name:
        from unittest.mock import AsyncMock, MagicMock

        mock_response = MagicMock()
        mock_response.status_code = 200

        async def _fake_post(*_args, **_kwargs):
            return mock_response

        monkeypatch.setattr("httpx.AsyncClient.post", _fake_post)
