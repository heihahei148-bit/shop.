from datetime import datetime, timedelta
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.cart import CartItem
from app.model.order import Order, OrderCreate, OrderItem, OrderStatusUpdate
from app.model.product import Product
from app.model.user import User
from app.utils.exceptions import AppException

# 生成订单号
def generate_order_no() -> str:
    return datetime.now().strftime("%Y%m%d%H%M%S") + uuid4().hex[:10]


async def restore_order_stock(order_id: int, db: AsyncSession):
    item_result = await db.execute(
        select(OrderItem).where(OrderItem.order_id == order_id)
    )
    order_items = item_result.scalars().all()

    for item in order_items:
        product_result = await db.execute(
            select(Product).where(Product.id == item.product_id)
        )
        product = product_result.scalar_one_or_none()

        if product:
            product.stock += item.quantity

# 创建订单
async def create_order(order_data: OrderCreate, current_user: User, db: AsyncSession):
    cart_result = await db.execute(
        select(CartItem, Product)
        .join(Product, CartItem.product_id == Product.id)
        .where(
            CartItem.user_id == current_user.id,
            Product.is_deleted == False,
        )
    )
    rows = cart_result.all()

    if not rows:
        raise AppException(message="购物车为空", code=400)

    total_amount = Decimal("0.00")
    order_items_data = []

    # 遍历购物车项，检查商品状态和库存
    for cart_item, product in rows:
        if product.status != "on":
            raise AppException(message=f"商品 {product.name} 未上架", code=400)

        if product.stock < cart_item.quantity:
            raise AppException(message=f"商品 {product.name} 库存不足", code=400)

        subtotal = product.price * cart_item.quantity
        total_amount += subtotal

        order_items_data.append(
            {
                "product": product,
                "cart_item": cart_item,
                "subtotal": subtotal,
            }
        )
    # 创建订单
    new_order = Order(
        order_no=generate_order_no(),
        user_id=current_user.id,
        total_amount=total_amount,
        status="pending",
        receiver_name=order_data.receiver_name,
        receiver_phone=order_data.receiver_phone,
        receiver_address=order_data.receiver_address,
    )

    db.add(new_order)
    await db.flush()

    for item in order_items_data:
        product = item["product"]
        cart_item = item["cart_item"]
        subtotal = item["subtotal"]

        order_item = OrderItem(
            order_id=new_order.id,
            product_id=product.id,
            product_name=product.name,
            product_price=product.price,
            quantity=cart_item.quantity,
            subtotal=subtotal,
        )
        db.add(order_item)

        product.stock -= cart_item.quantity
        await db.delete(cart_item)

    await db.commit()
    await db.refresh(new_order)

    return {
        "id": new_order.id,
        "order_no": new_order.order_no,
        "total_amount": str(new_order.total_amount),
        "status": new_order.status,
    }

# 获取用户订单列表
async def list_my_orders(current_user: User, db: AsyncSession):
    result = await db.execute(
        select(Order)
        .where(Order.user_id == current_user.id)
        .order_by(Order.id.desc())
    )
    orders = result.scalars().all()

    return [
        {
            "id": order.id,
            "order_no": order.order_no,
            "total_amount": str(order.total_amount),
            "status": order.status,
            "receiver_name": order.receiver_name,
            "receiver_phone": order.receiver_phone,
            "receiver_address": order.receiver_address,
            "created_at": order.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for order in orders
    ]    

# 获取订单详情
async def get_order_detail(
    order_id: int,
    current_user: User,
    db: AsyncSession,
    is_admin: bool = False,
):
    order_conditions = [Order.id == order_id]

    if not is_admin:
        order_conditions.append(Order.user_id == current_user.id)

    order_result = await db.execute(
        select(Order).where(*order_conditions)
    )
    order = order_result.scalar_one_or_none()

    if order is None:
        raise AppException(message="订单不存在", code=404)

    item_result = await db.execute(
        select(OrderItem).where(OrderItem.order_id == order.id)
    )
    order_items = item_result.scalars().all()

    return {
        "id": order.id,
        "order_no": order.order_no,
        "total_amount": str(order.total_amount),
        "status": order.status,
        "receiver_name": order.receiver_name,
        "receiver_phone": order.receiver_phone,
        "receiver_address": order.receiver_address,
        "created_at": order.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        "items": [
            {
                "id": item.id,
                "product_id": item.product_id,
                "product_name": item.product_name,
                "product_price": str(item.product_price),
                "quantity": item.quantity,
                "subtotal": str(item.subtotal),
            }
            for item in order_items
        ],
    }



# 取消订单
async def cancel_order(order_id: int, current_user: User, db: AsyncSession):
    order_result = await db.execute(
        select(Order).where(
            Order.id == order_id,
            Order.user_id == current_user.id,
        )
    )
    order = order_result.scalar_one_or_none()

    if order is None:
        raise AppException(message="订单不存在", code=404)

    if order.status != "pending":
        raise AppException(message="当前订单状态不能取消", code=400)

    await restore_order_stock(order.id, db)
    order.status = "cancelled"

    await db.commit()
    await db.refresh(order)

    return {
        "id": order.id,
        "order_no": order.order_no,
        "status": order.status,
    }


async def update_order_status(order_id: int, status_data: OrderStatusUpdate, db: AsyncSession):
    order_result = await db.execute(
        select(Order).where(Order.id == order_id)
    )
    order = order_result.scalar_one_or_none()

    if order is None:
        raise AppException(message="订单不存在", code=404)

    if order.status == "cancelled" and status_data.status != "cancelled":
        raise AppException(message="已取消订单不能恢复状态", code=400)

    if order.status == status_data.status:
        return {
            "id": order.id,
            "order_no": order.order_no,
            "status": order.status,
        }

    if status_data.status == "cancelled":
        if order.status != "pending":
            raise AppException(message="只有待付款订单可以取消并恢复库存", code=400)

        await restore_order_stock(order.id, db)

    order.status = status_data.status

    await db.commit()
    await db.refresh(order)

    return {
        "id": order.id,
        "order_no": order.order_no,
        "status": order.status,
    }


async def close_timeout_orders(db: AsyncSession, timeout_minutes: int):
    expired_time = datetime.now() - timedelta(minutes=timeout_minutes)

    order_result = await db.execute(
        select(Order).where(
            Order.status == "pending",
            Order.created_at <= expired_time,
        )
    )
    timeout_orders = order_result.scalars().all()
    closed_count = 0

    for order in timeout_orders:
        await restore_order_stock(order.id, db)
        order.status = "cancelled"
        closed_count += 1

    if closed_count:
        await db.commit()

    return closed_count


# 获取所有订单列表(管理员权限)
async def list_all_orders(db: AsyncSession):
    result = await db.execute(
        select(Order).order_by(Order.id.desc())
    )
    orders = result.scalars().all()

    return [
        {
            "id": order.id,
            "order_no": order.order_no,
            "user_id": order.user_id,
            "total_amount": str(order.total_amount),
            "status": order.status,
            "receiver_name": order.receiver_name,
            "receiver_phone": order.receiver_phone,
            "receiver_address": order.receiver_address,
            "created_at": order.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for order in orders
    ]    
