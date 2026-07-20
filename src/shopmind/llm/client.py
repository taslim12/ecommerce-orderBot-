"""OpenAI-compatible LLM client (M6 / SVC-01)."""

from __future__ import annotations

import asyncio
import json
import os
import time
from typing import Any

import httpx

from shopmind.exceptions import LLMUnavailableError


class LLMClient:
    def __init__(self) -> None:
        self.base_url = os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1")
        self.api_key = os.environ.get("OPENROUTER_API_KEY", os.environ.get("OPENAI_API_KEY", ""))
        self.model = os.environ.get("LLM_MODEL", "openrouter/free")
        self.mock = os.environ.get("LLM_MOCK", "").lower() in ("1", "true", "yes")

    def _mock_response(self, module: str, messages: list[dict[str, str]]) -> dict[str, Any]:
        user_text = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        if module == "order_bot":
            content = (
                "Great choice! We have the Classic Blue Hoodie. "
                "Would you like size Medium confirmed at $49.99?"
            )
        elif module == "order_extract":
            content = json.dumps(
                {
                    "customer_name": "Jordan Lee",
                    "items": [
                        {
                            "sku": "HD-BLU-M",
                            "name": "Classic Blue Hoodie",
                            "variant": "Medium",
                            "quantity": 1,
                            "unit_price": 49.99,
                        }
                    ],
                    "fulfillment": "delivery",
                    "delivery_address": "12 Gulshan Ave, Dhaka",
                    "subtotal": 49.99,
                    "notes": "Leave at reception",
                    "confidence": 0.94,
                }
            )
        elif module == "review_summarize":
            content = json.dumps(
                {
                    "overall_sentiment": "Mixed feedback on quality and sizing.",
                    "positive_themes": ["quality", "fabric feel"],
                    "negative_themes": ["sizing runs small"],
                    "recommended_actions": ["Update size chart"],
                    "word_count": 42,
                }
            )
        elif module == "review_analyze":
            try:
                reviews = json.loads(user_text)
            except json.JSONDecodeError:
                reviews = [user_text, user_text]
            if not isinstance(reviews, list):
                reviews = [reviews]
            results = []
            for i, _ in enumerate(reviews):
                results.append(
                    {
                        "review_index": i,
                        "sentiment": "neutral" if i == 0 else "negative",
                        "topics": ["quality", "shipping"] if i == 0 else ["sizing"],
                        "rating_signal": 3 if i == 0 else 1,
                        "would_recommend": None if i == 0 else False,
                    }
                )
            content = json.dumps(results)
        elif module == "content_transform":
            content = (
                "Crafted from premium cotton, this refined hoodie offers "
                "an impeccably comfortable silhouette."
            )
        elif module == "content_expand":
            content = json.dumps(
                {
                    "subject": "Flash Sale: 20% Off Hoodies",
                    "body": (
                        "Don't miss our flash sale! Enjoy 20% off all hoodies this weekend only. "
                        "Free shipping on orders over $50. Shop now and upgrade your wardrobe with "
                        "our premium cotton collection. Ends Sunday at midnight — act fast!"
                    ),
                }
            )
        else:
            content = "OK"
        return {
            "content": content,
            "prompt_tokens": 10,
            "completion_tokens": 20,
            "latency_ms": 50,
        }

    async def chat_completion(
        self,
        *,
        messages: list[dict[str, str]],
        temperature: float,
        module: str,
        template_slug: str,
        template_version: int,
        response_format: dict | None = None,
        force_mismatch: bool = False,
    ) -> dict[str, Any]:
        if os.environ.get("LLM_FORCE_FAIL", "").lower() in ("1", "true", "yes"):
            raise LLMUnavailableError("Order assistant is temporarily unavailable")

        if self.mock:
            result = self._mock_response(module, messages)
            if force_mismatch and module == "review_analyze":
                parsed = json.loads(result["content"])
                if isinstance(parsed, list) and len(parsed) > 1:
                    result["content"] = json.dumps([parsed[0]])
            return result

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": os.environ.get("APP_URL", "http://localhost:3000"),
            "X-Title": os.environ.get("APP_NAME", "ShopMind AI"),
        }
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }
        if response_format:
            payload["response_format"] = response_format

        last_error: Exception | None = None
        for attempt in range(3):
            try:
                start = time.perf_counter()
                async with httpx.AsyncClient(timeout=30.0) as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=headers,
                        json=payload,
                    )
                latency_ms = int((time.perf_counter() - start) * 1000)
                if response.status_code in (429, 503) and attempt < 2:
                    await asyncio.sleep(0.1 * (attempt + 1))
                    continue
                if response.status_code >= 400:
                    raise LLMUnavailableError("LLM provider returned an error")
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                usage = data.get("usage", {})
                return {
                    "content": content,
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "latency_ms": latency_ms,
                }
            except LLMUnavailableError:
                raise
            except Exception as exc:
                last_error = exc
                if attempt < 2:
                    await asyncio.sleep(0.1 * (attempt + 1))
                    continue
        raise LLMUnavailableError("Order assistant is temporarily unavailable") from last_error
