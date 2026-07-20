"""Shared service helpers."""

from __future__ import annotations

from typing import Any


def get_store(session: Any) -> Any | None:
    return getattr(session, "_store", None)


def product_to_dict(product: Any) -> dict[str, Any]:
    if isinstance(product, dict):
        price = product["price"]
        return {
            "id": str(product["id"]),
            "sku": product["sku"],
            "name": product["name"],
            "price": str(price) if not isinstance(price, str) else price,
            "variants": product.get("variants", []),
            "category": product["category"],
            "active": product.get("active", True),
        }
    return {
        "id": str(product.id),
        "sku": product.sku,
        "name": product.name,
        "price": str(product.price),
        "variants": product.variants or [],
        "category": product.category,
        "active": product.active,
    }
