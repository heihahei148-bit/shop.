from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.category import Category
from app.model.product import Product, ProductCreate, ProductStatusUpdate, ProductUpdate
from app.utils.exceptions import AppException

# 创建商品
async def create_product(product: ProductCreate, db: AsyncSession):
    category_result = await db.execute(
        select(Category).where(Category.id == product.category_id)
    )
    category = category_result.scalar_one_or_none()

    if category is None:
        raise AppException(message="商品分类不存在", code=404)

    if not category.is_active:
        raise AppException(message="商品分类已禁用", code=400)

    new_product = Product(
        category_id=product.category_id,
        name=product.name,
        description=product.description,
        price=product.price,
        stock=product.stock,
        cover_url=product.cover_url,
        status=product.status,
    )

    db.add(new_product)
    await db.commit()
    await db.refresh(new_product)

    return {
        "id": new_product.id,
        "category_id": new_product.category_id,
        "name": new_product.name,
        "description": new_product.description,
        "price": str(new_product.price),
        "stock": new_product.stock,
        "cover_url": new_product.cover_url,
        "status": new_product.status,
    }

# 更新商品
async def update_product(product_id: int, product_data: ProductUpdate, db: AsyncSession):
    result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.is_deleted == False,
        )
    )
    product = result.scalar_one_or_none()

    if product is None:
        raise AppException(message="商品不存在", code=404)

    update_data = product_data.model_dump(exclude_unset=True)

    if "category_id" in update_data:
        category_result = await db.execute(
            select(Category).where(Category.id == update_data["category_id"])
        )
        category = category_result.scalar_one_or_none()

        if category is None:
            raise AppException(message="商品分类不存在", code=404)

        if not category.is_active:
            raise AppException(message="商品分类已禁用", code=400)

    for key, value in update_data.items():
        setattr(product, key, value)

    await db.commit()
    await db.refresh(product)

    return {
        "id": product.id,
        "category_id": product.category_id,
        "name": product.name,
        "description": product.description,
        "price": str(product.price),
        "stock": product.stock,
        "cover_url": product.cover_url,
        "status": product.status,
    }

# 更新商品状态
async def update_product_status(product_id: int, status_data: ProductStatusUpdate, db: AsyncSession):
    result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.is_deleted == False,
        )
    )
    product = result.scalar_one_or_none()

    if product is None:
        raise AppException(message="商品不存在", code=404)

    product.status = status_data.status

    await db.commit()
    await db.refresh(product)

    return {
        "id": product.id,
        "status": product.status,
    }

# 删除商品
async def delete_product(product_id: int, db: AsyncSession):
    result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.is_deleted == False,
        )
    )
    product = result.scalar_one_or_none()

    if product is None:
        raise AppException(message="商品不存在", code=404)

    product.is_deleted = True

    await db.commit()

    return {
        "id": product_id,
    }

# 商品列表
async def list_products(
    db: AsyncSession,
    page: int = 1,
    page_size: int = 10,
    category_id: int | None = None,
    status: str | None = None,
    keyword: str | None = None,
):
    conditions = [Product.is_deleted == False]

    if category_id is not None:
        conditions.append(Product.category_id == category_id)

    if status is not None:
        conditions.append(Product.status == status)

    if keyword:
        conditions.append(Product.name.like(f"%{keyword}%"))

    total_result = await db.execute(
        select(func.count()).select_from(Product).where(*conditions)
    )
    total = total_result.scalar_one()

    result = await db.execute(
        select(Product)
        .where(*conditions)
        .order_by(Product.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    products = result.scalars().all()

    items = [
        {
            "id": item.id,
            "category_id": item.category_id,
            "name": item.name,
            "description": item.description,
            "price": str(item.price),
            "stock": item.stock,
            "cover_url": item.cover_url,
            "status": item.status,
        }
        for item in products
    ]

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": items,
    }

# 获取商品详情
async def get_product_detail(product_id: int, db: AsyncSession):
    result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.is_deleted == False,
        )
    )
    product = result.scalar_one_or_none()

    if product is None:
        raise AppException(message="商品不存在", code=404)

    return {
        "id": product.id,
        "category_id": product.category_id,
        "name": product.name,
        "description": product.description,
        "price": str(product.price),
        "stock": product.stock,
        "cover_url": product.cover_url,
        "status": product.status,
    }