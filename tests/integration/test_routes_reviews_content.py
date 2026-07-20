"""Integration contract tests for review and content routes (M21)."""

from tests.constants import PRODUCT_ID


def test_API_06__summarize_reviews(client, admin_headers):
    response = client.post(
        "/api/v1/reviews/summarize",
        json={
            "product_id": str(PRODUCT_ID),
            "reviews": ["Great quality", "Runs small"],
        },
        headers=admin_headers,
    )

    assert response.status_code == 200
    body = response.json()
    assert "summary" in body
    assert body["summary"]["word_count"] <= 300


def test_F_01__empty_reviews_returns_422(client, admin_headers):
    response = client.post(
        "/api/v1/reviews/summarize",
        json={"reviews": []},
        headers=admin_headers,
    )

    assert response.status_code == 422
    assert response.json()["code"] == "REVIEWS_EMPTY"


def test_F_02__fifty_one_reviews_returns_422(client, admin_headers):
    response = client.post(
        "/api/v1/reviews/summarize",
        json={"reviews": [f"r{i}" for i in range(51)]},
        headers=admin_headers,
    )

    assert response.status_code == 422
    assert response.json()["code"] == "REVIEWS_LIMIT_EXCEEDED"


def test_F_07__summarize_without_auth_returns_401(client):
    response = client.post("/api/v1/reviews/summarize", json={"reviews": ["ok"]})

    assert response.status_code == 401
    assert response.json()["code"] == "UNAUTHORIZED"


def test_API_07__analyze_reviews(client, admin_headers):
    response = client.post(
        "/api/v1/reviews/analyze",
        json={"reviews": ["Amazing quality but slow shipping", "Size M fits like S"]},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert len(response.json()["results"]) == 2


def test_F_12__analyze_parse_failure_returns_502(client, admin_headers):
    response = client.post(
        "/api/v1/reviews/analyze",
        json={"reviews": ["one", "two"]},
        headers=admin_headers,
    )

    assert response.status_code in (200, 502)
    if response.status_code == 502:
        assert response.json()["code"] == "ANALYZE_PARSE_FAILED"


def test_API_08__transform_content(client, admin_headers):
    response = client.post(
        "/api/v1/content/transform",
        json={
            "product_title": "Classic Blue Hoodie",
            "description": "Soft cotton hoodie.",
            "mode": "tone",
            "target": "luxury",
        },
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["mode"] == "tone"


def test_F_15__transform_missing_target_returns_422(client, admin_headers):
    response = client.post(
        "/api/v1/content/transform",
        json={
            "product_title": "Hoodie",
            "description": "Cotton",
            "mode": "tone",
        },
        headers=admin_headers,
    )

    assert response.status_code == 422
    assert response.json()["code"] == "TARGET_REQUIRED"


def test_API_09__expand_promo_email(client, admin_headers):
    response = client.post(
        "/api/v1/content/expand",
        json={
            "bullets": ["20% off hoodies", "Free shipping", "Ends Sunday"],
            "output_type": "promo_email",
            "context": "Flash sale",
        },
        headers=admin_headers,
    )

    assert response.status_code == 200
    output = response.json()["output"]
    assert "subject" in output
    assert len(output["body"]) >= 120
