"""Prompt template service (M7)."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from shopmind.exceptions import TemplateNotFoundError
from shopmind.models import PromptTemplate
from shopmind.services._helpers import get_store


async def get_template(session: Any, slug: str) -> dict[str, Any]:
    store = get_store(session)
    if store is not None:
        template = store.prompt_templates.get(slug)
        if not template:
            raise TemplateNotFoundError(f"Prompt template '{slug}' not found")
        return dict(template)

    result = await session.scalar(select(PromptTemplate).where(PromptTemplate.slug == slug))
    if result is None:
        raise TemplateNotFoundError(f"Prompt template '{slug}' not found")
    return {
        "slug": result.slug,
        "content": result.content,
        "temperature": float(result.temperature),
        "version": result.version,
    }


async def update_template(session: Any, slug: str, body: dict[str, Any]) -> dict[str, Any]:
    store = get_store(session)
    if store is not None:
        template = store.prompt_templates.get(slug)
        if not template:
            raise TemplateNotFoundError(f"Prompt template '{slug}' not found")
        template["content"] = body["content"]
        template["temperature"] = body["temperature"]
        template["version"] = template.get("version", 1) + 1
        return dict(template)

    result = await session.scalar(select(PromptTemplate).where(PromptTemplate.slug == slug))
    if result is None:
        raise TemplateNotFoundError(f"Prompt template '{slug}' not found")
    result.content = body["content"]
    result.temperature = body["temperature"]
    result.version += 1
    await session.flush()
    return {
        "slug": result.slug,
        "content": result.content,
        "temperature": float(result.temperature),
        "version": result.version,
    }
