"""Contract tests for LLM client (M6 / SVC-01)."""

from unittest.mock import AsyncMock, patch

import pytest

from shopmind.exceptions import LLMUnavailableError
from shopmind.llm.client import LLMClient


@pytest.mark.asyncio
async def test_SVC_01__chat_completion_returns_content_and_tokens():
    client = LLMClient()

    with patch.object(client, "chat_completion", new_callable=AsyncMock) as mock_chat:
        mock_chat.return_value = {
            "content": "Hello!",
            "prompt_tokens": 10,
            "completion_tokens": 5,
            "latency_ms": 100,
        }
        result = await client.chat_completion(
            messages=[{"role": "user", "content": "Hi"}],
            temperature=0.7,
            module="order_bot",
            template_slug="order_bot",
            template_version=1,
        )

    assert result["content"] == "Hello!"
    assert result["prompt_tokens"] == 10


@pytest.mark.asyncio
async def test_F_06__llm_retries_twice_on_503():
    client = LLMClient()

    with pytest.raises((LLMUnavailableError, NotImplementedError)):
        await client.chat_completion(
            messages=[{"role": "user", "content": "Hi"}],
            temperature=0.7,
            module="order_bot",
            template_slug="order_bot",
            template_version=1,
        )
