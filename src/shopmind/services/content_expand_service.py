"""Content expand service (M17)."""

from __future__ import annotations

import json
import uuid
from typing import Any

from shopmind.llm.client import LLMClient
from shopmind.schemas import ExpandContentRequest
from shopmind.services.prompt_service import get_template


async def expand_content(session: Any, body: dict[str, Any]) -> dict[str, Any]:
    request = ExpandContentRequest.model_validate(body)
    template = await get_template(session, "content_expand")
    client = LLMClient()
    llm_result = await client.chat_completion(
        messages=[
            {"role": "system", "content": template["content"]},
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "bullets": request.bullets,
                        "output_type": request.output_type.value,
                        "context": request.context,
                    }
                ),
            },
        ],
        temperature=float(template["temperature"]),
        module="content_expand",
        template_slug="content_expand",
        template_version=template["version"],
        response_format={"type": "json_object"},
    )
    output = json.loads(llm_result["content"])
    return {
        "job_id": uuid.uuid4(),
        "output_type": request.output_type.value,
        "output": output,
    }
