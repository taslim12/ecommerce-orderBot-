"""Contract tests for database session (M4)."""

import pytest

from shopmind.db.session import get_session


@pytest.mark.asyncio
async def test_M4__session_yields_and_closes():
    gen = get_session()

    try:
        session = await gen.__anext__()
        assert session is not None
    finally:
        await gen.aclose()
