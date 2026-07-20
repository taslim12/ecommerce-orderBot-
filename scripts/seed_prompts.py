"""Seed prompt templates (M23). Idempotent upsert by slug."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from sqlalchemy import select

from shopmind.db.session import get_session_factory
from shopmind.models import PromptTemplate
from shopmind.services.order_bot_service import ORDER_BOT_PROMPT, ORDER_BOT_TEMPERATURE

PROMPT_TEMPLATES: list[dict] = [
    {
        "slug": "order_bot",
        "content": ORDER_BOT_PROMPT,
        "temperature": ORDER_BOT_TEMPERATURE,
    },
    {
        "slug": "order_extract",
        "content": (
            "Extract a structured order JSON from the conversation. Return only valid JSON "
            "matching OrderPayload: customer_name, items (sku, name, variant, quantity, "
            "unit_price), fulfillment, delivery_address when delivery, subtotal, notes, confidence."
        ),
        "temperature": 0.2,
    },
    {
        "slug": "review_summarize",
        "content": (
            "Summarize the following product reviews. Return JSON with overall_sentiment, "
            "positive_themes, negative_themes, recommended_actions, and word_count (max 300)."
        ),
        "temperature": 0.5,
    },
    {
        "slug": "review_analyze",
        "content": (
            "Analyze each review. Return a JSON array with one object per review: review_index, "
            "sentiment (positive|neutral|negative), topics, rating_signal (1-5), would_recommend "
            "(bool or null)."
        ),
        "temperature": 0.3,
    },
    {
        "slug": "content_transform",
        "content": (
            "Transform product copy per the requested mode (translate, tone, html, seo_description). "
            "Preserve factual accuracy. Return only the transformed output text or HTML."
        ),
        "temperature": 0.7,
    },
    {
        "slug": "content_expand",
        "content": (
            "Expand bullet points into campaign copy. Return JSON appropriate to output_type "
            "(e.g. promo_email with subject and body, instagram_caption, ad_copy, sms)."
        ),
        "temperature": 0.8,
    },
]


async def seed_prompts() -> int:
    factory = get_session_factory()
    inserted = 0
    updated = 0
    async with factory() as session:
        for item in PROMPT_TEMPLATES:
            existing = await session.scalar(
                select(PromptTemplate).where(PromptTemplate.slug == item["slug"])
            )
            if existing is None:
                session.add(
                    PromptTemplate(
                        slug=item["slug"],
                        content=item["content"],
                        temperature=item["temperature"],
                        version=1,
                    )
                )
                inserted += 1
            elif item["slug"] == "order_bot" and (
                existing.content != item["content"]
                or existing.temperature != item["temperature"]
            ):
                existing.content = item["content"]
                existing.temperature = item["temperature"]
                existing.version += 1
                updated += 1
        await session.commit()
    return inserted, updated


def main() -> None:
    inserted, updated = asyncio.run(seed_prompts())
    print(
        f"seed_prompts: {inserted} new, {updated} updated, "
        f"{len(PROMPT_TEMPLATES)} total slugs defined"
    )


if __name__ == "__main__":
    main()
