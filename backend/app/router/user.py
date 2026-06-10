from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.config.database import get_db
from app.config.redis import redis_client
from app.config.settings import settings
from app.model.user import UserRegister, UserLogin
from app.service.user_service import get_user_by_id, list_users, login_user, register_user
from app.utils.response import success
from app.utils.exceptions import AppException
from app.utils.redis_keys import token_blacklist_key
from app.utils.security import decode_access_token


router = APIRouter(prefix="/users", tags=["用户"])


bearer_scheme = HTTPBearer()

# 获取当前用户信息
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
db: AsyncSession = Depends(get_db),
):
    # 从Authorization请求头中获取JWT令牌
    token = credentials.credentials
    # 验证JWT令牌
    payload = decode_access_token(token)
    jti = payload.get("jti")

    if settings.redis_enabled and redis_client and jti:
        is_blacklisted = await redis_client.exists(token_blacklist_key(jti))
        if is_blacklisted:
            raise AppException(message="登录已失效，请重新登录", code=401)

    # sub 是 JWT 令牌中的用户ID
    user_id = payload.get("sub")
    if user_id is None:
        raise AppException(message="无效的登录凭证", code=401)

    # 验证用户是否存在
    # 从数据库中查询用户
    db_user = await get_user_by_id(int(user_id), db)
    if db_user is None:
        raise AppException(message="用户不存在", code=401)

    return db_user

# 验证用户角色是否为管理员
async def require_admin(current_user=Depends(get_current_user)):
    if current_user.role != "admin":
        raise AppException(message="权限不足", code=403)

    return current_user
    
# 获取管理员后台路由
@router.get("/admin/dashboard")
async def admin_dashboard(current_user=Depends(require_admin)):
    return success(
        data={
            "message": "欢迎进入管理员后台",
            "admin": current_user.username,
        },
        message="获取成功",
    )


@router.get("/admin/list")
async def admin_user_list(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(require_admin),
):
    data = await list_users(db)
    return success(data=data, message="获取成功")


# 用户注册路由
@router.post("/register")
async def register(user: UserRegister , db: AsyncSession = Depends(get_db)):
    data = await register_user(user, db)
    return success(data=data, message="注册成功")

# 用户登录路由
@router.post("/login")
async def login(user: UserLogin, request: Request, db: AsyncSession = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    data = await login_user(user, db, client_ip)
    return success(data=data, message="登录成功")

# 获取当前用户信息路由
@router.get("/me")
async def get_me(current_user=Depends(get_current_user)):
    return success(
        data={
            "id": current_user.id,
            "username": current_user.username,
            "role": current_user.role,
        },
        message="获取成功",
    )    


@router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)):
    payload = decode_access_token(credentials.credentials)
    jti = payload.get("jti")
    exp = payload.get("exp")

    if settings.redis_enabled and redis_client and jti and exp:
        ttl = int(exp - datetime.now(timezone.utc).timestamp())

        if ttl > 0:
            await redis_client.setex(token_blacklist_key(jti), ttl, "1")

    return success(message="退出成功")
