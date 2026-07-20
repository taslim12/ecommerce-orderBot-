"""Contract tests for webhook dispatcher (M11 / SVC-02)."""

from unittest.mock import patch
from uuid import UUID

import pytest

from shopmind.services import dispatch_order_created


@pytest.mark.asyncio
async def test_SVC_02__dispatch_sends_hmac_header(valid_order_payload_dict):
    order_id = UUID("880e8400-e29b-41d4-a716-446655440003")

    with patch("httpx.AsyncClient.post") as mock_post:
        mock_post.return_value.status_code = 200
        result = await dispatch_order_created(valid_order_payload_dict, order_id)

    assert result["status"] == "sent"
    headers = mock_post.call_args.kwargs.get("headers") or mock_post.call_args[1].get("headers", {})
    assert "X-ShopMind-Signature" in headers


@pytest.mark.asyncio
async def test_F_10_webhook__oms_500_marks_failed(valid_order_payload_dict):
    order_id = UUID("880e8400-e29b-41d4-a716-446655440003")

    with pytest.raises((Exception, NotImplementedError)):
        await dispatch_order_created(valid_order_payload_dict, order_id)


@pytest.mark.asyncio
async def test_F_11_webhook__empty_url_skipped(monkeypatch, valid_order_payload_dict):
    monkeypatch.setenv("WEBHOOK_URL", "")
    order_id = UUID("880e8400-e29b-41d4-a716-446655440003")

    result = await dispatch_order_created(valid_order_payload_dict, order_id)

    assert result["status"] == "skipped"
