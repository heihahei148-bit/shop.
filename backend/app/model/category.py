"""
商品分类模型模块

定义商品分类相关的数据库模型和数据验证模型。
"""
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base
from pydantic import BaseModel, Field


class Category(Base):
    """
    商品分类数据库模型
    
    对应数据库表: categories
    
    Attributes:
        id: 分类ID（主键）
        name: 分类名称（唯一）
        sort: 排序值（用于排序显示）
        is_active: 是否启用
        created_at: 创建时间
        updated_at: 更新时间
    """
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="分类ID")
    name: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False, comment="分类名称")
    sort: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="排序值")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, comment="是否启用")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False, comment="更新时间")


class CategoryCreate(BaseModel):
    """
    创建分类请求模型
    
    用于验证创建分类时提交的数据。
    
    Attributes:
        name: 分类名称（1-50字符）
        sort: 排序值（默认0，非负整数）
    """
    name: str = Field(min_length=1, max_length=50, description="分类名称")
    sort: int = Field(default=0, ge=0, description="排序值")


class CategoryUpdate(BaseModel):
    """
    更新分类请求模型
    
    用于验证更新分类时提交的数据，所有字段均为可选。
    
    Attributes:
        name: 分类名称（1-50字符）
        sort: 排序值（非负整数）
        is_active: 是否启用
    """
    name: str | None = Field(default=None, min_length=1, max_length=50, description="分类名称")
    sort: int | None = Field(default=None, ge=0, description="排序值")
    is_active: bool | None = Field(default=None, description="是否启用")
