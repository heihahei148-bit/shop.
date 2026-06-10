"""
商品模型模块

定义商品相关的数据库模型和数据验证模型。
"""
from datetime import datetime
from decimal import Decimal
from typing import Literal

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base
from pydantic import BaseModel, Field


class Product(Base):
    """
    商品数据库模型
    
    对应数据库表: products
    
    Attributes:
        id: 商品ID（主键）
        category_id: 分类ID（外键）
        name: 商品名称
        description: 商品描述
        price: 商品价格（精度10位，小数点后2位）
        stock: 库存数量
        cover_url: 商品封面图URL
        status: 商品状态（on-上架/off-下架）
        is_deleted: 是否删除（软删除）
        created_at: 创建时间
        updated_at: 更新时间
    """
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="商品ID")
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False, index=True, comment="分类ID")
    name: Mapped[str] = mapped_column(String(100), index=True, nullable=False, comment="商品名称")
    description: Mapped[str | None] = mapped_column(Text, nullable=True, comment="商品描述")
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, comment="商品价格")
    stock: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="库存")
    cover_url: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="商品封面图")
    status: Mapped[str] = mapped_column(String(20), default="off", nullable=False, comment="商品状态")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False, comment="更新时间")
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0", nullable=False, comment="是否删除")


class ProductCreate(BaseModel):
    """
    创建商品请求模型
    
    用于验证创建商品时提交的数据。
    
    Attributes:
        category_id: 分类ID（必须大于0）
        name: 商品名称（1-100字符）
        description: 商品描述（可选，最长1000字符）
        price: 商品价格（必须大于0）
        stock: 库存数量（默认0，非负整数）
        cover_url: 商品封面图URL（可选）
        status: 商品状态（默认off，可选on/off）
    """
    category_id: int = Field(gt=0, description="分类ID")
    name: str = Field(min_length=1, max_length=100, description="商品名称")
    description: str | None = Field(default=None, max_length=1000, description="商品描述")
    price: Decimal = Field(gt=0, description="商品价格")
    stock: int = Field(default=0, ge=0, description="库存")
    cover_url: str | None = Field(default=None, max_length=255, description="商品封面图")
    status: Literal["on", "off"] = Field(default="off", description="商品状态")


class ProductUpdate(BaseModel):
    """
    更新商品请求模型
    
    用于验证更新商品时提交的数据，所有字段均为可选。
    
    Attributes:
        category_id: 分类ID（大于0）
        name: 商品名称（1-100字符）
        description: 商品描述（最长1000字符）
        price: 商品价格（大于0）
        stock: 库存数量（非负整数）
        cover_url: 商品封面图URL
        status: 商品状态（on/off）
    """
    category_id: int | None = Field(default=None, gt=0, description="分类ID")
    name: str | None = Field(default=None, min_length=1, max_length=100, description="商品名称")
    description: str | None = Field(default=None, max_length=1000, description="商品描述")
    price: Decimal | None = Field(default=None, gt=0, description="商品价格")
    stock: int | None = Field(default=None, ge=0, description="库存")
    cover_url: str | None = Field(default=None, max_length=255, description="商品封面图")
    status: Literal["on", "off"] | None = Field(default=None, description="商品状态")


class ProductStatusUpdate(BaseModel):
    """
    更新商品状态请求模型
    
    用于单独更新商品上架/下架状态。
    
    Attributes:
        status: 商品状态（on-上架/off-下架）
    """
    status: Literal["on", "off"] = Field(description="商品状态")
