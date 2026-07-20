"""Contract tests for prompt template service (M7 / API-11)."""

import pytest

from shopmind.services import get_template, update_template


@pytest.mark.asyncio
async def test_API_11__get_template_by_slug(mock_session):
    result = await get_template(mock_session, "order_bot")

    assert result["slug"] == "order_bot"
    assert result["version"] >= 1


@pytest.mark.asyncio
async def test_API_11__update_increments_version(mock_session):
    result = await update_template(
        mock_session,
        "order_bot",
        {"content": "You are OrderBot...", "temperature": 0.7},
    )

    assert result["version"] >= 2
