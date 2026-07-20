"""Integration tests for FastAPI app (M19)."""

from shopmind.main import app


def test_M19__health_endpoint_exists(client):
    response = client.get("/docs")

    assert response.status_code == 200


def test_M19__error_envelope_shape_on_failure(client, admin_headers):
    response = client.post(
        "/api/v1/reviews/summarize",
        json={"reviews": []},
        headers=admin_headers,
    )

    assert response.status_code == 422
    body = response.json()
    assert body.get("code") == "REVIEWS_EMPTY"
    assert "error" in body
