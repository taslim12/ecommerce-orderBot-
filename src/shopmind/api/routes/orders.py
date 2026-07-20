"""Order and product routes (M20)."""

from fastapi import APIRouter, Depends

from shopmind.auth import verify_admin_token
from shopmind.db.session import get_session
from shopmind.schemas import SendMessageRequest, StartConversationRequest
from shopmind.services import (
    extract_order,
    get_order_by_id,
    list_active_products,
    process_message,
    start_conversation,
)

router = APIRouter(tags=["orders"])


@router.get("/products")
async def get_products(session=Depends(get_session)):
    products = await list_active_products(session)
    return {"products": products}


@router.post("/orders/conversations", status_code=201)
async def create_conversation(body: StartConversationRequest, session=Depends(get_session)):
    return await start_conversation(session, body.model_dump(exclude_none=True))


@router.post("/orders/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: str, body: SendMessageRequest, session=Depends(get_session)
):
    return await process_message(session, conversation_id, body.model_dump())


@router.post("/orders/conversations/{conversation_id}/extract")
async def extract(conversation_id: str, session=Depends(get_session)):
    return await extract_order(session, conversation_id)


@router.get("/orders/{order_id}")
async def get_order(
    order_id: str,
    session=Depends(get_session),
    _admin: str = Depends(verify_admin_token),
):
    return await get_order_by_id(session, order_id)
