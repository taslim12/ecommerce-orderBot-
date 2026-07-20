"""Contract tests for product and catalog services (M8, M9)."""

import pytest

from shopmind.services import build_snapshot, list_active_products


@pytest.mark.asyncio
async def test_API_01__list_active_products_only(mock_session, sample_product_dict):
    products = await list_active_products(mock_session)

    assert all(p.get("active", True) for p in products)
    assert products[0]["sku"] == sample_product_dict["sku"]


@pytest.mark.asyncio
async def test_API_02__catalog_snapshot_immutable_copy(mock_session, catalog_snapshot):
    snapshot = await build_snapshot(mock_session)

    assert len(snapshot) >= 1
    snapshot[0]["price"] = "0.00"
    fresh = await build_snapshot(mock_session)
    assert fresh[0]["price"] != "0.00"
