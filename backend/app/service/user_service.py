from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.redis import redis_client
from app.config.settings import settings
from app.model.user import User, UserLogin, UserRegister
from app.utils.exceptions import AppException
from app.utils.redis_keys import login_limit_key
from app.utils.security import create_access_token, hash_password, verify_password


async def list_users(db: AsyncSession):
    result = await db.execute(
        select(User).order_by(User.id.desc())
    )
    users = result.scalars().all()

    return [
        {
            "id": user.id,
            "username": user.username,
            "role": user.role,
            "created_at": user.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for user in users
    ]



# 用户注册服务
async def register_user(user: UserRegister, db: AsyncSession):
    # 检查用户名是否存在
    result = await db.execute(
        select(User).where(User.username == user.username)
    )
    exist_user = result.scalar_one_or_none()
    # 如果用户名存在，抛出异常
    if exist_user:
        raise AppException(message="用户名已存在", code=400)

    # 创建新用户
    new_user = User(
        username=user.username,
        hashed_password=hash_password(user.password),
        role="user",
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return {
        "id": new_user.id,
        "username": new_user.username,
        "role": new_user.role,
    }

# 用户登录服务
async def login_user(user: UserLogin, db: AsyncSession, client_ip: str = "unknown"):
    limit_key = login_limit_key(user.username, client_ip)

    if settings.redis_enabled and redis_client:
        fail_count = await redis_client.get(limit_key)
        if fail_count and int(fail_count) >= settings.login_limit_times:
            raise AppException(
                message=f"登录失败次数过多，请 {settings.login_limit_seconds} 秒后再试",
                code=429,
            )

    result = await db.execute(
        select(User).where(User.username == user.username)
    )
    db_user = result.scalar_one_or_none()

    if db_user is None:
        await record_login_failure(limit_key)
        raise AppException(message="用户名或密码错误", code=401)

    if not verify_password(user.password, db_user.hashed_password):
        await record_login_failure(limit_key)
        raise AppException(message="用户名或密码错误", code=401)

    token = create_access_token({"sub": str(db_user.id)})

    if settings.redis_enabled and redis_client:
        await redis_client.delete(limit_key)

    return {
        "access_token": token,
        "token_type": "bearer",
    }

# 根据ID查询用户服务
async def get_user_by_id(user_id: int, db: AsyncSession):
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    return result.scalar_one_or_none()


async def record_login_failure(limit_key: str):
    if not settings.redis_enabled or not redis_client:
        return

    count = await redis_client.incr(limit_key)

    if count == 1:
        await redis_client.expire(limit_key, settings.login_limit_seconds)
