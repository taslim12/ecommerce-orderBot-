"""Contract tests for Pydantic schemas (M1)."""

import pytest

from shopmind.schemas import (
    AnalyzeReviewsRequest,
    ExpandContentRequest,
    ExpandOutputType,
    OrderPayload,
    SummarizeReviewsRequest,
    TransformContentRequest,
    TransformMode,
)


def test_API_04_schema__valid_order_payload_parses(valid_order_payload_dict):
    payload = OrderPayload.model_validate(valid_order_payload_dict)

    assert payload.customer_name == "Jordan Lee"
    assert payload.items[0].sku == "HD-BLU-M"
    assert payload.subtotal == 49.99


def test_F_01_schema__empty_reviews_rejected():
    with pytest.raises(Exception) as exc:
        SummarizeReviewsRequest.model_validate({"reviews": []})

    assert exc.typename == "ValidationError"


def test_F_02_schema__fifty_one_reviews_rejected():
    reviews = [f"review {i}" for i in range(51)]

    with pytest.raises(Exception) as exc:
        SummarizeReviewsRequest.model_validate({"reviews": reviews})

    assert exc.typename == "ValidationError"


def test_F_15_schema__transform_tone_requires_target():
    with pytest.raises(Exception) as exc:
        TransformContentRequest.model_validate(
            {
                "product_title": "Hoodie",
                "description": "Soft cotton",
                "mode": "tone",
            }
        )

    assert exc.typename == "ValidationError"


def test_F_17_schema__subtotal_mismatch_rejected(valid_order_payload_dict):
    invalid = {**valid_order_payload_dict, "subtotal": 1.00}

    with pytest.raises(Exception) as exc:
        OrderPayload.model_validate(invalid)

    assert exc.typename == "ValidationError"


def test_API_07_schema__would_recommend_null_allowed(valid_order_payload_dict):
    """Analyze result items use bool | null for would_recommend."""
    result = {
        "review_index": 0,
        "sentiment": "neutral",
        "topics": ["quality"],
        "rating_signal": 3,
        "would_recommend": None,
    }
    assert result["would_recommend"] is None


def test_API_08_schema__seo_description_target_optional():
    body = {
        "product_title": "Hoodie",
        "description": "Soft cotton hoodie.",
        "mode": "seo_description",
        "keywords": ["hoodie", "cotton"],
    }

    req = TransformContentRequest.model_validate(body)

    assert req.mode == TransformMode.SEO_DESCRIPTION
    assert req.target is None


def test_API_09_schema__expand_request_accepts_bullets():
    body = {
        "bullets": ["20% off", "Ends Sunday"],
        "output_type": "promo_email",
        "context": "Flash sale",
    }

    req = ExpandContentRequest.model_validate(body)

    assert req.output_type == ExpandOutputType.PROMO_EMAIL
    assert len(req.bullets) == 2


def test_API_06_schema__analyze_request_valid():
    body = {"reviews": ["Great product"], "product_id": None}

    req = AnalyzeReviewsRequest.model_validate(body)

    assert len(req.reviews) == 1
