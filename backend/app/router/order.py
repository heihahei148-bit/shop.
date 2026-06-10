from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.model.order import OrderCreate, OrderStatusUpdate
from app.router.user import get_current_user, require_admin
from app.service.order_service import (
    cancel_order,
    create_order,
    get_order_detail,
    list_all_orders,
    list_my_orders,
    update_order_status,
)
from app.utils.response import success


router = APIRouter(prefix="/orders", tags=["订单"])


@router.post("")
async def create(
    order_data: OrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = await create_order(order_data, current_user, db)
    return success(data=data, message="下单成功")


# 获取我的订单
@router.get("/my")
async def my_orders(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = await list_my_orders(current_user, db)
    return success(data=data, message="获取成功")

# 获取所有订单
@router.get("/admin/list")
async def admin_list(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
):
    data = await list_all_orders(db)
    return success(data=data, message="获取成功")

# 获取订单详情
@router.get("/{order_id}")
async def detail(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = await get_order_detail(
        order_id=order_id,
        current_user=current_user,
        db=db,
        is_admin=current_user.role == "admin",
    )
    return success(data=data, message="获取成功")

# 取消订单
@router.patch("/{order_id}/cancel")
async def cancel(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    data = await cancel_order(order_id, current_user, db)
    return success(data=data, message="取消成功")    


@router.patch("/{order_id}/status")
async def update_status(
    order_id: int,
    status_data: OrderStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
):
    data = await update_order_status(order_id, status_data, db)
    return success(data=data, message="更新成功")
