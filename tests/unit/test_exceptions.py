"""Contract tests for domain exceptions (M2)."""

import pytest

from shopmind.exceptions import (
    CatalogValidationError,
    ConversationClosedError,
    LLMUnavailableError,
    ShopMindError,
    UnauthorizedError,
    exception_to_http,
)


def test_F_06_exception__llm_unavailable_maps_503():
    exc = LLMUnavailableError("Order assistant is temporarily unavailable")

    assert exc.code == "LLM_UNAVAILABLE"
    assert exc.http_status == 503


def test_F_07_exception__unauthorized_maps_401():
    exc = UnauthorizedError("Authentication required")

    assert exc.code == "UNAUTHORIZED"
    assert exc.http_status == 401


def test_F_03_exception__conversation_closed_maps_409():
    exc = ConversationClosedError("Conversation is not accepting messages")

    assert exc.code == "CONVERSATION_CLOSED"
    assert exc.http_status == 409


def test_F_08_exception__catalog_validation_maps_422():
    exc = CatalogValidationError("Item price does not match catalog", detail={"sku": "HD-BLU-M"})

    assert exc.code == "CATALOG_PRICE_MISMATCH"
    assert exc.http_status == 422


def test_M2_exception_to_http__returns_envelope():
    exc = ShopMindError("Failed", detail={"field": "sku"})
    exc.code = "INVALID_SKU"
    exc.http_status = 422

    status, body = exception_to_http(exc)

    assert status == 422
    assert body["code"] == "INVALID_SKU"
    assert "error" in body
