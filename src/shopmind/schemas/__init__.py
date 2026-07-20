"""Pydantic v2 schemas and enums (M1)."""

from __future__ import annotations

from enum import StrEnum
from typing import Self
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, model_validator


class ConversationStatus(StrEnum):
    ACTIVE = "active"
    COMPLETED = "completed"
    EXTRACTED = "extracted"


class OrderStatus(StrEnum):
    PENDING = "pending"
    CONFIRMED = "confirmed"


class WebhookStatus(StrEnum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    SKIPPED = "skipped"


class FulfillmentType(StrEnum):
    PICKUP = "pickup"
    DELIVERY = "delivery"


class TransformMode(StrEnum):
    TRANSLATE = "translate"
    TONE = "tone"
    HTML = "html"
    SEO_DESCRIPTION = "seo_description"


class ExpandOutputType(StrEnum):
    PROMO_EMAIL = "promo_email"
    INSTAGRAM_CAPTION = "instagram_caption"
    AD_COPY = "ad_copy"
    SMS = "sms"


class Sentiment(StrEnum):
    POSITIVE = "positive"
    NEUTRAL = "neutral"
    NEGATIVE = "negative"


class ReviewTopic(StrEnum):
    QUALITY = "quality"
    SIZING = "sizing"
    SHIPPING = "shipping"
    PRICE = "price"
    PACKAGING = "packaging"
    CUSTOMER_SERVICE = "customer_service"
    OTHER = "other"


class ErrorResponse(BaseModel):
    error: str
    code: str
    detail: object | None = None


class OrderItem(BaseModel):
    sku: str = Field(min_length=1, max_length=64)
    name: str = Field(min_length=1, max_length=256)
    variant: str = Field(default="", max_length=128)
    quantity: int = Field(ge=1)
    unit_price: float = Field(ge=0)


class OrderPayload(BaseModel):
    customer_name: str = Field(min_length=1, max_length=128)
    items: list[OrderItem] = Field(min_length=1)
    fulfillment: FulfillmentType
    delivery_address: str | None = None
    subtotal: float = Field(ge=0)
    notes: str = ""
    confidence: float = Field(ge=0, le=1)

    @model_validator(mode="after")
    def validate_subtotal(self) -> Self:
        computed = sum(item.quantity * item.unit_price for item in self.items)
        if abs(self.subtotal - computed) > 0.01:
            raise ValueError("subtotal must equal sum of line items")
        if self.fulfillment == FulfillmentType.DELIVERY and not self.delivery_address:
            raise ValueError("delivery_address required for delivery fulfillment")
        return self


class StartConversationRequest(BaseModel):
    customer_name: str | None = Field(default=None, max_length=128)


class StartConversationResponse(BaseModel):
    id: UUID
    status: ConversationStatus
    customer_name: str | None
    greeting: str


class SendMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4096)


class AssistantMessageResponse(BaseModel):
    id: UUID
    role: str
    content: str


class SendMessageResponse(BaseModel):
    assistant_message: AssistantMessageResponse


class SummarizeReviewsRequest(BaseModel):
    product_id: UUID | None = None
    reviews: list[str] = Field(min_length=1, max_length=50)

    @field_validator("reviews")
    @classmethod
    def reviews_non_empty_strings(cls, reviews: list[str]) -> list[str]:
        if not reviews:
            raise ValueError("reviews must not be empty")
        if any(not r.strip() for r in reviews):
            raise ValueError("reviews must not contain blank entries")
        return reviews


class AnalyzeReviewsRequest(BaseModel):
    product_id: UUID | None = None
    reviews: list[str] = Field(min_length=1, max_length=50)

    @field_validator("reviews")
    @classmethod
    def reviews_non_empty_strings(cls, reviews: list[str]) -> list[str]:
        if not reviews:
            raise ValueError("reviews must not be empty")
        return reviews


class AnalyzeReviewResult(BaseModel):
    review_index: int = Field(ge=0)
    sentiment: Sentiment
    topics: list[ReviewTopic]
    rating_signal: int = Field(ge=1, le=5)
    would_recommend: bool | None = None


class TransformContentRequest(BaseModel):
    product_title: str = Field(min_length=1, max_length=256)
    description: str = Field(min_length=1)
    mode: TransformMode
    target: str | None = None
    keywords: list[str] | None = None

    @model_validator(mode="after")
    def validate_target_for_mode(self) -> Self:
        if self.mode in (TransformMode.TRANSLATE, TransformMode.TONE) and not self.target:
            raise ValueError("target is required for translate and tone modes")
        return self


class ExpandContentRequest(BaseModel):
    bullets: list[str] = Field(min_length=1)
    output_type: ExpandOutputType
    context: str | None = None

    @field_validator("bullets")
    @classmethod
    def bullets_non_empty(cls, bullets: list[str]) -> list[str]:
        if not bullets or any(not b.strip() for b in bullets):
            raise ValueError("bullets must not be empty")
        return bullets


class ProductCreateRequest(BaseModel):
    sku: str = Field(min_length=1, max_length=64, pattern=r"^[A-Z0-9-]+$")
    name: str = Field(min_length=1, max_length=256)
    price: float = Field(ge=0)
    variants: list[dict[str, str]] = Field(default_factory=list)
    category: str = Field(min_length=1, max_length=64)
    active: bool = True


class PromptTemplateUpdateRequest(BaseModel):
    content: str = Field(min_length=1)
    temperature: float = Field(ge=0, le=2)
