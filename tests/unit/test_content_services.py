"""Contract tests for content services (M16, M17 / API-08, API-09)."""

import pytest

from shopmind.services import expand_content, transform_content


@pytest.mark.asyncio
async def test_API_08__transform_tone_returns_output(mock_session):
    body = {
        "product_title": "Classic Blue Hoodie",
        "description": "Soft cotton hoodie.",
        "mode": "tone",
        "target": "luxury",
    }

    result = await transform_content(mock_session, body)

    assert result["mode"] == "tone"
    assert len(result["output"]) > 0


@pytest.mark.asyncio
async def test_F_15__transform_tone_missing_target(mock_session):
    body = {
        "product_title": "Hoodie",
        "description": "Cotton",
        "mode": "tone",
    }

    with pytest.raises(Exception) as exc:
        await transform_content(mock_session, body)

    assert exc.typename in ("ShopMindError", "NotImplementedError", "ValidationError")


@pytest.mark.asyncio
async def test_API_09__expand_promo_email_returns_subject_and_body(mock_session):
    body = {
        "bullets": ["20% off hoodies", "Ends Sunday"],
        "output_type": "promo_email",
        "context": "Flash sale",
    }

    result = await expand_content(mock_session, body)

    assert result["output_type"] == "promo_email"
    assert "subject" in result["output"]
    assert "body" in result["output"]
    assert len(result["output"]["body"]) >= 120
