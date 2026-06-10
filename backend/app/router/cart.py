from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.model.cart import CartItemAdd, CartItemUpdate
from app.router.user import get_current_user
from app.service.cart_service import (
    add_cart_item,
    delete_cart_item,
    list_cart_items,
    update_cart_item_quantity,
)
from app.utils.response import success


router = APIRouter(prefix="/cart/items", tags=["购物车"])


@router.post("")
async def add(
    cart_data: CartItemAdd,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = await add_cart_item(cart_data, current_user, db)
    return success(data=data, message="添加成功")


@router.get("")
async def list_my_cart(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = await list_cart_items(current_user, db)
    return success(data=data, message="获取成功")


@router.put("/{item_id}")
async def update_quantity(
    item_id: int,
    cart_data: CartItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = await update_cart_item_quantity(item_id, cart_data, current_user, db)
    return success(data=data, message="更新成功")


@router.delete("/{item_id}")
async def delete(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = await delete_cart_item(item_id, current_user, db)
    return success(data=data, message="删除成功")