"""Integration contract tests for order routes (M20 / API-01–04)."""

from tests.constants import CONVERSATION_ID


def test_API_01__returns_active_products(client):
    response = client.get("/api/v1/products")

    assert response.status_code == 200
    body = response.json()
    assert "products" in body
    assert body["products"][0]["sku"] == "HD-BLU-M"
    assert isinstance(body["products"][0]["price"], str)


def test_API_02__creates_conversation_with_greeting(client):
    response = client.post(
        "/api/v1/orders/conversations",
        json={"customer_name": "Jordan Lee"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["status"] == "active"
    assert "greeting" in body
    assert "ShopMind Store" in body["greeting"]


def test_F_09__empty_catalog_blocks_conversation(client, mock_session):
    response = client.post("/api/v1/orders/conversations", json={})

    assert response.status_code in (503, 500)
    if response.status_code == 503:
        assert response.json()["code"] == "CATALOG_EMPTY"


def test_API_03__send_message_returns_assistant(client):
    conv_id = str(CONVERSATION_ID)
    response = client.post(
        f"/api/v1/orders/conversations/{conv_id}/messages",
        json={"content": "I'd like a blue hoodie in medium"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["assistant_message"]["role"] == "assistant"


def test_F_03__message_on_closed_conversation_returns_409(client):
    conv_id = str(CONVERSATION_ID)
    response = client.post(
        f"/api/v1/orders/conversations/{conv_id}/messages",
        json={"content": "Hello"},
    )

    assert response.status_code == 409
    assert response.json()["code"] == "CONVERSATION_CLOSED"


def test_API_04__extract_returns_order(client, valid_order_payload_dict):
    conv_id = str(CONVERSATION_ID)
    response = client.post(f"/api/v1/orders/conversations/{conv_id}/extract", json={})

    assert response.status_code == 200
    body = response.json()
    assert body["order"]["status"] == "pending"
    assert body["order"]["payload"]["customer_name"]


def test_F_04__duplicate_extract_returns_409_with_order_id(client):
    conv_id = str(CONVERSATION_ID)

    client.post(f"/api/v1/orders/conversations/{conv_id}/extract", json={})
    response = client.post(f"/api/v1/orders/conversations/{conv_id}/extract", json={})

    assert response.status_code == 409
    body = response.json()
    assert body["code"] == "CONVERSATION_ALREADY_EXTRACTED"
    assert "order_id" in body.get("detail", {})


def test_F_05__message_after_extract_returns_409(client):
    conv_id = str(CONVERSATION_ID)
    client.post(f"/api/v1/orders/conversations/{conv_id}/extract", json={})

    response = client.post(
        f"/api/v1/orders/conversations/{conv_id}/messages",
        json={"content": "One more item"},
    )

    assert response.status_code == 409
    assert response.json()["code"] == "CONVERSATION_CLOSED"
