"""Content transform service (M16)."""

from __future__ import annotations

import uuid
from typing import Any

from shopmind.llm.client import LLMClient
from shopmind.schemas import TransformContentRequest
from shopmind.services.prompt_service import get_template


async def transform_content(session: Any, body: dict[str, Any]) -> dict[str, Any]:
    request = TransformContentRequest.model_validate(body)
    template = await get_template(session, "content_transform")
    client = LLMClient()
    llm_result = await client.chat_completion(
        messages=[
            {"role": "system", "content": template["content"]},
            {
                "role": "user",
                "content": (
                    f"Title: {request.product_title}\n"
                    f"Description: {request.description}\n"
                    f"Mode: {request.mode}\n"
                    f"Target: {request.target or ''}"
                ),
            },
        ],
        temperature=float(template["temperature"]),
        module="content_transform",
        template_slug="content_transform",
        template_version=template["version"],
    )
    return {
        "job_id": uuid.uuid4(),
        "mode": request.mode.value,
        "output": llm_result["content"],
    }
