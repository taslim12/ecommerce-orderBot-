"""Product repository (M8)."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from shopmind.models import Product
from shopmind.services._helpers import get_store, product_to_dict


async def list_active_products(session: Any) -> list[dict[str, Any]]:
    store = get_store(session)
    if store is not None:
        return [product_to_dict(p) for p in store.list_active_products()]

    result = await session.scalars(select(Product).where(Product.active.is_(True)))
    products = result.all()
    return [product_to_dict(p) for p in products]


async def create_product(session: Any, body: dict[str, Any]) -> dict[str, Any]:
    store = get_store(session)
    if store is not None:
        import uuid
        from decimal import Decimal

        product = {
            "id": uuid.uuid4(),
            "sku": body["sku"],
            "name": body["name"],
            "price": Decimal(str(body["price"])),
            "variants": body.get("variants", []),
            "category": body["category"],
            "active": body.get("active", True),
        }
        store.products.append(product)
        return product_to_dict(product)

    product = Product(
        sku=body["sku"],
        name=body["name"],
        price=body["price"],
        variants=body.get("variants", []),
        category=body["category"],
        active=body.get("active", True),
    )
    session.add(product)
    await session.flush()
    return product_to_dict(product)
