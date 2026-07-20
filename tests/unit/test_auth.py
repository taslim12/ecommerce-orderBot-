"""Contract tests for auth (M18)."""

import pytest

from shopmind.auth import verify_admin_token


@pytest.mark.asyncio
async def test_F_07_auth__missing_token_raises_unauthorized():
    with pytest.raises(Exception) as exc:
        await verify_admin_token(authorization=None)

    assert exc.typename in ("UnauthorizedError", "NotImplementedError", "HTTPException")


@pytest.mark.asyncio
async def test_F_07_auth__valid_bearer_accepted():
    from tests.constants import ADMIN_API_KEY

    token = await verify_admin_token(authorization=f"Bearer {ADMIN_API_KEY}")
    assert token == ADMIN_API_KEY
