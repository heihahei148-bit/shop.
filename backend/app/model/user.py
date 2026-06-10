"""
用户模型模块

定义用户相关的数据库模型和数据验证模型。
"""
from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from pydantic import BaseModel, Field

from app.config.database import Base


class User(Base):
    """
    用户数据库模型
    
    对应数据库表: users
    
    Attributes:
        id: 用户ID（主键）
        username: 用户名（唯一）
        hashed_password: 哈希密码
        role: 用户角色（user/admin）
        created_at: 创建时间
        updated_at: 更新时间
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="用户ID")
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False, comment="用户名")
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False, comment="哈希密码")
    role: Mapped[str] = mapped_column(String(20), default="user", nullable=False, comment="角色")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False, comment="更新时间")


class UserRegister(BaseModel):
    """
    用户注册请求模型
    
    用于验证用户注册时提交的数据。
    
    Attributes:
        username: 用户名（3-20字符）
        password: 密码（6-32字符）
    """
    username: str = Field(min_length=3, max_length=20, description="用户名")
    password: str = Field(min_length=6, max_length=32, description="用户密码")


class UserLogin(BaseModel):
    """
    用户登录请求模型
    
    用于验证用户登录时提交的数据。
    
    Attributes:
        username: 用户名（3-20字符）
        password: 密码（6-32字符）
    """
    username: str = Field(min_length=3, max_length=20, description="用户名")
    password: str = Field(min_length=6, max_length=32, description="用户密码")
