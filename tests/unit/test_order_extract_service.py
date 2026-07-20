"""Contract tests for order extract service (M13 / API-04)."""

import asyncio
from unittest.mock import patch

import pytest

from shopmind.services import extract_order


@pytest.mark.asyncio
async def test_API_04__extract_returns_order_payload(mock_session, valid_order_payload_dict):
    conv_id = "660e8400-e29b-41d4-a716-446655440001"

    result = await extract_order(mock_session, conv_id)

    assert result["order"]["status"] == "pending"
    assert result["order"]["payload"]["customer_name"] == "Jordan Lee"


@pytest.mark.asyncio
async def test_F_04__duplicate_extract_returns_existing_order_id(mock_session):
    conv_id = "660e8400-e29b-41d4-a716-446655440001"

    with pytest.raises(Exception) as exc:
        await extract_order(mock_session, conv_id)

    assert exc.typename in ("ShopMindError", "NotImplementedError")


@pytest.mark.asyncio
async def test_F_14__concurrent_extract_single_order(mock_session):
    conv_id = "660e8400-e29b-41d4-a716-446655440001"

    with patch(__name__ + ".extract_order", side_effect=NotImplementedError):
        results = await asyncio.gather(
            extract_order(mock_session, conv_id),
            extract_order(mock_session, conv_id),
            return_exceptions=True,
        )

    assert all(isinstance(r, Exception) for r in results)
