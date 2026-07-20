"""Domain exceptions (M2)."""


class ShopMindError(Exception):
    """Base domain error."""

    code: str = "INTERNAL_ERROR"
    http_status: int = 500

    def __init__(self, message: str, detail: object | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.detail = detail


class LLMUnavailableError(ShopMindError):
    code = "LLM_UNAVAILABLE"
    http_status = 503


class CatalogValidationError(ShopMindError):
    code = "CATALOG_PRICE_MISMATCH"
    http_status = 422


class ConversationClosedError(ShopMindError):
    code = "CONVERSATION_CLOSED"
    http_status = 409


class UnauthorizedError(ShopMindError):
    code = "UNAUTHORIZED"
    http_status = 401


class CatalogEmptyError(ShopMindError):
    code = "CATALOG_EMPTY"
    http_status = 503


class ConversationNotFoundError(ShopMindError):
    code = "CONVERSATION_NOT_FOUND"
    http_status = 404


class ConversationAlreadyExtractedError(ShopMindError):
    code = "CONVERSATION_ALREADY_EXTRACTED"
    http_status = 409


class OrderNotFoundError(ShopMindError):
    code = "ORDER_NOT_FOUND"
    http_status = 404


class TemplateNotFoundError(ShopMindError):
    code = "TEMPLATE_NOT_FOUND"
    http_status = 404


class ReviewsEmptyError(ShopMindError):
    code = "REVIEWS_EMPTY"
    http_status = 422


class ReviewsLimitExceededError(ShopMindError):
    code = "REVIEWS_LIMIT_EXCEEDED"
    http_status = 422


class TargetRequiredError(ShopMindError):
    code = "TARGET_REQUIRED"
    http_status = 422


class AnalyzeParseFailedError(ShopMindError):
    code = "ANALYZE_PARSE_FAILED"
    http_status = 502


class InvalidSkuError(ShopMindError):
    code = "INVALID_SKU"
    http_status = 422


def exception_to_http(exc: ShopMindError) -> tuple[int, dict]:
    """Map domain exception to HTTP status and error envelope."""
    return exc.http_status, {
        "error": exc.message,
        "code": exc.code,
        "detail": exc.detail,
    }
