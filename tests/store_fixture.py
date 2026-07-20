"""In-memory store for pytest sessions."""

from __future__ import annotations

import copy
import uuid
from decimal import Decimal
from typing import Any

from tests.constants import CONVERSATION_ID, PRODUCT_ID


class MemoryStore:
    def __init__(self) -> None:
        self.products: list[dict[str, Any]] = [
            {
                "id": PRODUCT_ID,
                "sku": "HD-BLU-M",
                "name": "Classic Blue Hoodie",
                "price": Decimal("49.99"),
                "variants": [{"label": "size", "value": "M"}, {"label": "color", "value": "Blue"}],
                "category": "apparel",
                "active": True,
            }
        ]
        self.prompt_templates: dict[str, dict[str, Any]] = {
            "order_bot": {
                "slug": "order_bot",
                "content": "You are OrderBot for {{store_name}}.",
                "temperature": 0.7,
                "version": 1,
            },
            "order_extract": {
                "slug": "order_extract",
                "content": "Extract order JSON.",
                "temperature": 0.2,
                "version": 1,
            },
            "review_summarize": {
                "slug": "review_summarize",
                "content": "Summarize reviews.",
                "temperature": 0.5,
                "version": 1,
            },
            "review_analyze": {
                "slug": "review_analyze",
                "content": "Analyze reviews.",
                "temperature": 0.3,
                "version": 1,
            },
            "content_transform": {
                "slug": "content_transform",
                "content": "Transform content.",
                "temperature": 0.7,
                "version": 1,
            },
            "content_expand": {
                "slug": "content_expand",
                "content": "Expand content.",
                "temperature": 0.8,
                "version": 1,
            },
        }
        self.llm_logs: list[dict[str, Any]] = []
        self.empty_catalog = False
        self.duplicate_extract_mode = False
        self.force_analyze_mismatch = False
        self.conversations: dict[uuid.UUID, dict[str, Any]] = {
            CONVERSATION_ID: {
                "id": CONVERSATION_ID,
                "customer_name": "Jordan Lee",
                "status": "active",
                "catalog_snapshot": [],
                "prompt_template_version": 1,
                "messages": [
                    {"id": uuid.uuid4(), "role": "system", "content": "system prompt"},
                    {
                        "id": uuid.uuid4(),
                        "role": "assistant",
                        "content": "Hi Jordan! Welcome to ShopMind Store. What would you like to order today?",
                    },
                ],
            }
        }
        self.conversations[CONVERSATION_ID]["catalog_snapshot"] = self._catalog_list()
        self.conversations_extracted = False
        self.orders: dict[uuid.UUID, dict[str, Any]] = {}

    def _catalog_list(self) -> list[dict[str, Any]]:
        if self.empty_catalog:
            return []
        return [copy.deepcopy(p) for p in self.products if p.get("active", True)]

    def list_active_products(self) -> list[dict[str, Any]]:
        return self._catalog_list()

    def build_snapshot(self) -> list[dict[str, Any]]:
        return copy.deepcopy(self._catalog_list())
