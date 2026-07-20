"""Review analyze service (M15)."""

from __future__ import annotations

import json
import uuid
from typing import Any

from shopmind.exceptions import ShopMindError
from shopmind.llm.client import LLMClient
from shopmind.schemas import AnalyzeReviewsRequest
from shopmind.services._helpers import get_store
from shopmind.services.prompt_service import get_template


async def analyze_reviews(session: Any, body: dict[str, Any]) -> dict[str, Any]:
    request = AnalyzeReviewsRequest.model_validate(body)
    template = await get_template(session, "review_analyze")
    client = LLMClient()
    store = get_store(session)
    force_mismatch = bool(store and getattr(store, "force_analyze_mismatch", False))
    llm_result = await client.chat_completion(
        messages=[
            {"role": "system", "content": template["content"]},
            {"role": "user", "content": json.dumps(request.reviews)},
        ],
        temperature=float(template["temperature"]),
        module="review_analyze",
        template_slug="review_analyze",
        template_version=template["version"],
        response_format={"type": "json_object"},
        force_mismatch=force_mismatch,
    )

    try:
        parsed = json.loads(llm_result["content"])
        if isinstance(parsed, dict) and "results" in parsed:
            results = parsed["results"]
        elif isinstance(parsed, list):
            results = parsed
        else:
            exc = ShopMindError("Failed to parse analyze response")
            exc.code = "ANALYZE_PARSE_FAILED"
            exc.http_status = 502
            raise exc
    except (json.JSONDecodeError, KeyError) as err:
        exc = ShopMindError("Failed to parse analyze response")
        exc.code = "ANALYZE_PARSE_FAILED"
        exc.http_status = 502
        raise exc from err

    if len(results) != len(request.reviews):
        exc = ShopMindError("Analyze result count does not match input reviews")
        exc.code = "ANALYZE_PARSE_FAILED"
        exc.http_status = 502
        raise exc

    return {"job_id": uuid.uuid4(), "results": results}
