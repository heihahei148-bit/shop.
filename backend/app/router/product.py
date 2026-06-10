from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.router.user import require_admin

from app.utils.response import success
from app.model.product import ProductCreate, ProductStatusUpdate, ProductUpdate
from app.service.product_service import (
    create_product,
    delete_product,
    get_product_detail,
    list_products,
    update_product,
    update_product_status,
)

router = APIRouter(prefix="/products", tags=["商品"])

# 创建商品
@router.post("")
async def create(
    product: ProductCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
):
    data = await create_product(product, db)
    return success(data=data, message="创建成功")

# 获取商品列表
@router.get("")
async def list_all(
    page: int = 1,
    page_size: int = 10,
    category_id: int | None = None,
    status: str | None = None,
    keyword: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    data = await list_products(
        db=db,
        page=page,
        page_size=page_size,
        category_id=category_id,
        status=status,
        keyword=keyword,
    )
    return success(data=data, message="获取成功")

# 获取商品详情
@router.put("/{product_id}")
async def update(
    product_id: int,
    product: ProductUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
):
    data = await update_product(product_id, product, db)
    return success(data=data, message="更新成功")


@router.patch("/{product_id}/status")
async def update_status(
    product_id: int,
    status_data: ProductStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
):
    data = await update_product_status(product_id, status_data, db)
    return success(data=data, message="操作成功")


@router.delete("/{product_id}")
async def delete(
    product_id: int,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
):
    data = await delete_product(product_id, db)
    return success(data=data, message="删除成功")