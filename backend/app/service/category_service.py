from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.model.category import Category, CategoryCreate, CategoryUpdate
from app.utils.exceptions import AppException


async def list_categories(db: AsyncSession):
    result = await db.execute(
        select(Category).order_by(Category.sort.asc(), Category.id.desc())
    )
    categories = result.scalars().all()

    return [
        {
            "id": category.id,
            "name": category.name,
            "sort": category.sort,
            "is_active": category.is_active,
            "created_at": category.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for category in categories
    ]


async def create_category(category: CategoryCreate, db: AsyncSession):
    result = await db.execute(
        select(Category).where(Category.name == category.name)
    )
    exist_category = result.scalar_one_or_none()

    if exist_category:
        raise AppException(message="分类名称已存在", code=400)

    new_category = Category(
        name=category.name,
        sort=category.sort,
    )

    db.add(new_category)
    await db.commit()
    await db.refresh(new_category)

    return {
        "id": new_category.id,
        "name": new_category.name,
        "sort": new_category.sort,
        "is_active": new_category.is_active,
    }


async def update_category(category_id: int, category_data: CategoryUpdate, db: AsyncSession):
    result = await db.execute(
        select(Category).where(Category.id == category_id)
    )
    category = result.scalar_one_or_none()

    if category is None:
        raise AppException(message="分类不存在", code=404)

    update_data = category_data.model_dump(exclude_unset=True)

    if "name" in update_data and update_data["name"] != category.name:
        name_result = await db.execute(
            select(Category).where(Category.name == update_data["name"])
        )
        exist_category = name_result.scalar_one_or_none()

        if exist_category:
            raise AppException(message="分类名称已存在", code=400)

    for key, value in update_data.items():
        setattr(category, key, value)

    await db.commit()
    await db.refresh(category)

    return {
        "id": category.id,
        "name": category.name,
        "sort": category.sort,
        "is_active": category.is_active,
    }
