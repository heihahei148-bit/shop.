from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


from app.model.product import Product
from app.model.user import User
from app.utils.exceptions import AppException
from app.model.cart import CartItem, CartItemAdd, CartItemUpdate

# 添加购物车项
async def add_cart_item(cart_data: CartItemAdd, current_user: User, db: AsyncSession):
    product_result = await db.execute(
        select(Product).where(
            Product.id == cart_data.product_id,
            Product.is_deleted == False,
        )
    )
    product = product_result.scalar_one_or_none()

    if product is None:
        raise AppException(message="商品不存在", code=404)

    if product.status != "on":
        raise AppException(message="商品未上架", code=400)

    if product.stock < cart_data.quantity:
        raise AppException(message="商品库存不足", code=400)

    cart_result = await db.execute(
        select(CartItem).where(
            CartItem.user_id == current_user.id,
            CartItem.product_id == cart_data.product_id,
        )
    )
    # 检查购物车项是否存在
    cart_item = cart_result.scalar_one_or_none()

    if cart_item:
        new_quantity = cart_item.quantity + cart_data.quantity
        if product.stock < new_quantity:
            raise AppException(message="商品库存不足", code=400)

        cart_item.quantity = new_quantity
    else:
        cart_item = CartItem(
            user_id=current_user.id,
            product_id=cart_data.product_id,
            quantity=cart_data.quantity,
        )
        # 添加购物车项
        db.add(cart_item)
    # 提交事务
    await db.commit()
    # 刷新购物车项
    await db.refresh(cart_item)

    return {
        "id": cart_item.id,
        "product_id": cart_item.product_id,
        "quantity": cart_item.quantity,
    }



# 获取购物车项列表
async def list_cart_items(current_user: User, db: AsyncSession):
    result = await db.execute(
        select(CartItem, Product)
        .join(Product, CartItem.product_id == Product.id)
        .where(
            CartItem.user_id == current_user.id,
            Product.is_deleted == False,
        )
        .order_by(CartItem.id.desc())
    )
    rows = result.all()

    items = []
    total_amount = 0

    for cart_item, product in rows:
        subtotal = product.price * cart_item.quantity
        total_amount += subtotal

        items.append(
            {
                "id": cart_item.id,
                "product_id": product.id,
                "product_name": product.name,
                "cover_url": product.cover_url,
                "price": str(product.price),
                "quantity": cart_item.quantity,
                "stock": product.stock,
                "status": product.status,
                "subtotal": str(subtotal),
            }
        )

    return {
        "items": items,
        "total_amount": str(total_amount),
    }    

# 更新购物车项数量
async def update_cart_item_quantity(
    item_id: int,
    cart_data: CartItemUpdate,
    current_user: User,
    db: AsyncSession,
):
    result = await db.execute(
        select(CartItem, Product)
        .join(Product, CartItem.product_id == Product.id)
        .where(
            CartItem.id == item_id,
            CartItem.user_id == current_user.id,
            Product.is_deleted == False,
        )
    )
    row = result.one_or_none()

    if row is None:
        raise AppException(message="购物车商品不存在", code=404)

    cart_item, product = row

    if product.status != "on":
        raise AppException(message="商品未上架", code=400)

    if product.stock < cart_data.quantity:
        raise AppException(message="商品库存不足", code=400)

    cart_item.quantity = cart_data.quantity

    await db.commit()
    await db.refresh(cart_item)

    return {
        "id": cart_item.id,
        "product_id": cart_item.product_id,
        "quantity": cart_item.quantity,
    }

# 删除购物车项
async def delete_cart_item(item_id: int, current_user: User, db: AsyncSession):
    result = await db.execute(
        select(CartItem).where(
            CartItem.id == item_id,
            CartItem.user_id == current_user.id,
        )
    )
    cart_item = result.scalar_one_or_none()

    if cart_item is None:
        raise AppException(message="购物车商品不存在", code=404)

    await db.delete(cart_item)
    await db.commit()

    return {
        "id": item_id,
    }    