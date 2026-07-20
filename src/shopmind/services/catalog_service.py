"""Catalog snapshot builder (M9)."""

from __future__ import annotations

from typing import Any

from shopmind.services._helpers import get_store
from shopmind.services.product_service import list_active_products


async def build_snapshot(session: Any) -> list[dict[str, Any]]:
    store = get_store(session)
    if store is not None:
        return store.build_snapshot()
    products = await list_active_products(session)
    return [dict(p) for p in products]
