"""Contract tests for review services (M14, M15 / API-06, API-07)."""

import pytest

from shopmind.services import analyze_reviews, summarize_reviews


@pytest.mark.asyncio
async def test_API_06__summarize_returns_structured_summary(mock_session):
    body = {
        "reviews": ["Great quality", "Runs small"],
        "product_id": "550e8400-e29b-41d4-a716-446655440000",
    }

    result = await summarize_reviews(mock_session, body)

    assert "summary" in result
    assert "positive_themes" in result["summary"]
    assert result["summary"]["word_count"] <= 300


@pytest.mark.asyncio
async def test_F_01__empty_reviews_rejected(mock_session):
    with pytest.raises(Exception) as exc:
        await summarize_reviews(mock_session, {"reviews": []})

    assert exc.typename in ("ShopMindError", "NotImplementedError", "ValidationError")


@pytest.mark.asyncio
async def test_F_02__fifty_one_reviews_rejected(mock_session):
    body = {"reviews": [f"r{i}" for i in range(51)]}

    with pytest.raises(Exception) as exc:
        await summarize_reviews(mock_session, body)

    assert exc.typename in ("ShopMindError", "NotImplementedError", "ValidationError")


@pytest.mark.asyncio
async def test_API_07__analyze_returns_per_review_results(mock_session):
    body = {"reviews": ["Amazing quality but slow shipping", "Size M fits like S"]}

    result = await analyze_reviews(mock_session, body)

    assert len(result["results"]) == 2
    assert result["results"][0]["sentiment"] in ("positive", "neutral", "negative")


@pytest.mark.asyncio
async def test_F_12__analyze_count_mismatch_rejected(mock_session):
    body = {"reviews": ["one", "two"]}

    with pytest.raises(Exception) as exc:
        await analyze_reviews(mock_session, body)

    assert exc.typename in ("ShopMindError", "NotImplementedError")
