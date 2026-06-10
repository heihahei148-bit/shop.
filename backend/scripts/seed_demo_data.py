import asyncio
from decimal import Decimal

from sqlalchemy import select

from app.config.database import AsyncSessionLocal
from app.model.category import Category
from app.model.product import Product
from app.model.user import User
from app.utils.security import hash_password


DEMO_USERS = [
    {"username": "admin", "password": "123456", "role": "admin"},
    {"username": "demo", "password": "123456", "role": "user"},
]

DEMO_CATEGORIES = [
    {"name": "手机数码", "sort": 1},
    {"name": "电脑办公", "sort": 2},
    {"name": "生活家电", "sort": 3},
]

DEMO_PRODUCTS = [
    {
        "category": "手机数码",
        "name": "iPhone 15",
        "description": "演示商品：手机数码分类下的上架商品。",
        "price": Decimal("5999.00"),
        "stock": 98,
        "status": "on",
    },
    {
        "category": "电脑办公",
        "name": "ThinkPad X1 Carbon",
        "description": "演示商品：电脑办公分类下的上架商品。",
        "price": Decimal("9999.00"),
        "stock": 12,
        "status": "on",
    },
    {
        "category": "生活家电",
        "name": "智能空气净化器",
        "description": "演示商品：库存较低，适合演示库存校验。",
        "price": Decimal("1299.00"),
        "stock": 5,
        "status": "on",
    },
]


async def get_or_create_user(db, username: str, password: str, role: str):
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()

    if user:
        return user

    user = User(
        username=username,
        hashed_password=hash_password(password),
        role=role,
    )
    db.add(user)
    return user


async def get_or_create_category(db, name: str, sort: int):
    result = await db.execute(select(Category).where(Category.name == name))
    category = result.scalar_one_or_none()

    if category:
        return category

    category = Category(name=name, sort=sort, is_active=True)
    db.add(category)
    await db.flush()
    return category


async def get_or_create_product(db, product_data: dict, category_id: int):
    result = await db.execute(select(Product).where(Product.name == product_data["name"]))
    product = result.scalar_one_or_none()

    if product:
        return product

    product = Product(
        category_id=category_id,
        name=product_data["name"],
        description=product_data["description"],
        price=product_data["price"],
        stock=product_data["stock"],
        status=product_data["status"],
        cover_url=product_data.get("cover_url"),
    )
    db.add(product)
    return product


async def main():
    async with AsyncSessionLocal() as db:
        for user_data in DEMO_USERS:
            await get_or_create_user(db, **user_data)

        category_map = {}
        for category_data in DEMO_CATEGORIES:
            category = await get_or_create_category(db, **category_data)
            category_map[category.name] = category

        for product_data in DEMO_PRODUCTS:
            category = category_map[product_data["category"]]
            await get_or_create_product(db, product_data, category.id)

        await db.commit()

    print("演示数据初始化完成")
    print("管理员：admin / 123456")
    print("普通用户：demo / 123456")


if __name__ == "__main__":
    asyncio.run(main())
