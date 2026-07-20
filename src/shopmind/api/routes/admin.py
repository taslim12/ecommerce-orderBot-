"""Admin routes (M22)."""

from fastapi import APIRouter, Depends

from shopmind.auth import verify_admin_token
from shopmind.db.session import get_session
from shopmind.schemas import ProductCreateRequest, PromptTemplateUpdateRequest
from shopmind.services import (
    close_conversation,
    create_product,
    dashboard,
    get_template,
    list_llm_logs,
    update_template,
)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/products")
async def admin_list_products(session=Depends(get_session), _admin: str = Depends(verify_admin_token)):
    from shopmind.services import list_active_products

    products = await list_active_products(session)
    return {"products": products}


@router.post("/products", status_code=201)
async def admin_create_product(
    body: ProductCreateRequest,
    session=Depends(get_session),
    _admin: str = Depends(verify_admin_token),
):
    return await create_product(session, body.model_dump())


@router.get("/prompts/{slug}")
async def read_prompt(slug: str, session=Depends(get_session), _admin: str = Depends(verify_admin_token)):
    return await get_template(session, slug)


@router.put("/prompts/{slug}")
async def write_prompt(
    slug: str,
    body: PromptTemplateUpdateRequest,
    session=Depends(get_session),
    _admin: str = Depends(verify_admin_token),
):
    return await update_template(session, slug, body.model_dump())


@router.get("/llm-logs")
async def admin_list_llm_logs(session=Depends(get_session), _admin: str = Depends(verify_admin_token)):
    return await list_llm_logs(session)


@router.get("/dashboard")
async def admin_dashboard(session=Depends(get_session), _admin: str = Depends(verify_admin_token)):
    return await dashboard(session)


@router.post("/conversations/{conversation_id}/close")
async def admin_close_conversation(
    conversation_id: str, session=Depends(get_session), _admin: str = Depends(verify_admin_token)
):
    return await close_conversation(session, conversation_id)
