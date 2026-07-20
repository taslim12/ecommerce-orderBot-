"""Content routes (M21)."""

from fastapi import APIRouter, Depends

from shopmind.auth import verify_admin_token
from shopmind.db.session import get_session
from shopmind.schemas import ExpandContentRequest, TransformContentRequest
from shopmind.services import expand_content, transform_content

router = APIRouter(tags=["content"])


@router.post("/content/transform")
async def transform(
    body: TransformContentRequest,
    session=Depends(get_session),
    _admin: str = Depends(verify_admin_token),
):
    return await transform_content(session, body.model_dump())


@router.post("/content/expand")
async def expand(
    body: ExpandContentRequest,
    session=Depends(get_session),
    _admin: str = Depends(verify_admin_token),
):
    return await expand_content(session, body.model_dump())
