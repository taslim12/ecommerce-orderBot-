"""Admin authentication (M18)."""

import os

from fastapi import Header

from shopmind.exceptions import UnauthorizedError


async def verify_admin_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise UnauthorizedError("Authentication required")
    token = authorization.removeprefix("Bearer ").strip()
    expected = os.environ.get("ADMIN_API_KEY", "")
    if not expected or token != expected:
        raise UnauthorizedError("Authentication required")
    return token
