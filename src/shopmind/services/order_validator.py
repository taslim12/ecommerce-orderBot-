"""OrderPayload catalog validator (M10 / SVC-03)."""

from __future__ import annotations

from typing import Any

from shopmind.exceptions import CatalogValidationError


def validate_against_catalog(payload: dict[str, Any], catalog_snapshot: list[dict[str, Any]]) -> None:
    catalog_by_sku = {item["sku"]: item for item in catalog_snapshot}
    computed_subtotal = 0.0

    for item in payload["items"]:
        sku = item["sku"]
        if sku not in catalog_by_sku:
            exc = CatalogValidationError(f"SKU not found in catalog: {sku}", detail={"sku": sku})
            exc.code = "INVALID_SKU"
            raise exc

        catalog_item = catalog_by_sku[sku]
        catalog_price = float(catalog_item["price"])
        unit_price = float(item["unit_price"])
        if abs(catalog_price - unit_price) > 0.01:
            raise CatalogValidationError(
                "Item price does not match catalog",
                detail={"sku": sku, "expected": catalog_price, "actual": unit_price},
            )
        computed_subtotal += item["quantity"] * unit_price

    subtotal = float(payload["subtotal"])
    if abs(computed_subtotal - subtotal) > 0.01:
        raise CatalogValidationError(
            "Subtotal does not match line items",
            detail={"expected": computed_subtotal, "actual": subtotal},
        )
