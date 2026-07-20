"""Review summarize service (M14)."""

from __future__ import annotations

import json
import uuid
from typing import Any

from shopmind.llm.client import LLMClient
from shopmind.schemas import SummarizeReviewsRequest
from shopmind.services.prompt_service import get_template


async def summarize_reviews(session: Any, body: dict[str, Any]) -> dict[str, Any]:
    request = SummarizeReviewsRequest.model_validate(body)
    template = await get_template(session, "review_summarize")
    client = LLMClient()
    reviews = request.reviews

    chunks = [reviews[i : i + 30] for i in range(0, len(reviews), 30)]
    summaries = []
    for chunk in chunks:
        llm_result = await client.chat_completion(
            messages=[
                {"role": "system", "content": template["content"]},
                {"role": "user", "content": json.dumps(chunk)},
            ],
            temperature=float(template["temperature"]),
            module="review_summarize",
            template_slug="review_summarize",
            template_version=template["version"],
            response_format={"type": "json_object"},
        )
        summaries.append(json.loads(llm_result["content"]))

    if len(summaries) == 1:
        summary = summaries[0]
    else:
        pos_themes: list[str] = []
        neg_themes: list[str] = []
        word_count = 0
        sentiments: list[str] = []
        for s in summaries:
            pos_themes.extend(s.get("positive_themes", []))
            neg_themes.extend(s.get("negative_themes", []))
            word_count += s.get("word_count", 0)
            sentiments.append(s.get("overall_sentiment", ""))
        summary = {
            "overall_sentiment": " ".join(sentiments),
            "positive_themes": list(dict.fromkeys(pos_themes))[:5],
            "negative_themes": list(dict.fromkeys(neg_themes))[:5],
            "recommended_actions": summaries[0].get("recommended_actions", []),
            "word_count": word_count,
        }

    return {"job_id": uuid.uuid4(), "summary": summary}
