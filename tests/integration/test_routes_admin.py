"""Integration contract tests for admin routes (M22 / API-05, API-10–14)."""

from tests.constants import CONVERSATION_ID, ORDER_ID, PRODUCT_ID


def test_F_07__llm_logs_without_auth_returns_401(client):
    response = client.get("/api/v1/admin/llm-logs")

    assert response.status_code == 401
    assert response.json()["code"] == "UNAUTHORIZED"


def test_API_12__list_llm_logs(client, admin_headers):
    response = client.get("/api/v1/admin/llm-logs", headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert "logs" in body
    assert "total" in body


def test_API_11__get_prompt_template(client, admin_headers):
    response = client.get("/api/v1/admin/prompts/order_bot", headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["slug"] == "order_bot"
    assert body["version"] >= 1


def test_API_11__update_prompt_increments_version(client, admin_headers):
    response = client.put(
        "/api/v1/admin/prompts/order_bot",
        json={"content": "You are OrderBot for {{store_name}}.", "temperature": 0.7},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["version"] >= 2


def test_API_10__create_product(client, admin_headers, sample_product_dict):
    response = client.post(
        "/api/v1/admin/products",
        json={
            "sku": sample_product_dict["sku"],
            "name": sample_product_dict["name"],
            "price": 49.99,
            "variants": sample_product_dict["variants"],
            "category": sample_product_dict["category"],
            "active": True,
        },
        headers=admin_headers,
    )

    assert response.status_code == 201
    assert response.json()["sku"] == "HD-BLU-M"


def test_API_05__get_order_by_id(client, admin_headers):
    response = client.get(f"/api/v1/orders/{ORDER_ID}", headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["id"] == str(ORDER_ID)


def test_API_13__dashboard_aggregates(client, admin_headers):
    response = client.get("/api/v1/admin/dashboard", headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert "recent_conversations" in body
    assert "recent_orders" in body


def test_API_14__close_conversation(client, admin_headers):
    conv_id = str(CONVERSATION_ID)
    response = client.post(
        f"/api/v1/admin/conversations/{conv_id}/close",
        json={},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"


def test_F_18__shopper_routes_public_no_auth_required(client):
    """Order routes remain public by design for MVP."""
    response = client.get("/api/v1/products")

    assert response.status_code != 401
