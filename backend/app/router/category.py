from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.model.category import CategoryCreate, CategoryUpdate
from app.router.user import require_admin
from app.service.category_service import create_category, list_categories, update_category
from app.utils.response import success


router = APIRouter(prefix="/categories", tags=["商品分类"])


@router.get("")
async def list_all(db: AsyncSession = Depends(get_db)):
    data = await list_categories(db)
    return success(data=data, message="获取成功")


@router.post("")
async def create(
    category: CategoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
):
    data = await create_category(category, db)
    return success(data=data, message="创建成功")


@router.put("/{category_id}")
async def update(
    category_id: int,
    category: CategoryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
):
    data = await update_category(category_id, category, db)
    return success(data=data, message="更新成功")
