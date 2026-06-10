"""
安全工具模块

提供密码哈希、JWT令牌生成与验证等安全相关功能。
"""
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from passlib.context import CryptContext

from app.config.settings import settings
from app.utils.exceptions import AppException

# 密码哈希上下文
# 使用bcrypt算法进行密码加密，自动处理算法更新
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    对明文密码进行哈希加密
    
    Args:
        password: 明文密码
        
    Returns:
        str: 哈希后的密码
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证明文密码与哈希密码是否匹配
    
    Args:
        plain_password: 明文密码
        hashed_password: 哈希密码
        
    Returns:
        bool: 匹配返回True，否则返回False
    """
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict) -> str:
    """
    创建JWT访问令牌
    
    Args:
        data: 包含用户信息的字典，需包含sub（用户ID）字段
        
    Returns:
        str: JWT令牌字符串
    """
    to_encode = data.copy()
    # 设置令牌过期时间
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
    # 添加过期时间和唯一标识
    to_encode.update({"exp": expire, "jti": uuid4().hex})

    return jwt.encode(
        to_encode,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def decode_access_token(token: str) -> dict:
    """
    解码并验证JWT令牌
    
    Args:
        token: JWT令牌字符串
        
    Returns:
        dict: 解码后的payload数据
        
    Raises:
        AppException: 令牌过期或无效时抛出异常
    """
    try:
        return jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.ExpiredSignatureError:
        raise AppException(message="登录已过期", code=401)
    except jwt.InvalidTokenError:
        raise AppException(message="无效的登录凭证", code=401)
