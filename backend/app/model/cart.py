"""
购物车模型模块

定义购物车相关的数据库模型和数据验证模型。
"""
from datetime import datetime

from pydantic import BaseModel, Field
from sqlalchemy import DateTime, ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class CartItem(Base):
    """
    购物车项数据库模型
    
    对应数据库表: cart_items
    
    每个用户可以有多个购物车项，同一商品在购物车中只能有一个记录（通过唯一约束保证）。
    
    Attributes:
        id: 购物车项ID（主键）
        user_id: 用户ID（外键）
        product_id: 商品ID（外键）
        quantity: 商品数量（默认1）
        created_at: 创建时间
        updated_at: 更新时间
    """
    __tablename__ = "cart_items"
    __table_args__ = (
        UniqueConstraint("user_id", "product_id", name="uq_cart_user_product"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="购物车项ID")
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True, comment="用户ID")
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True, comment="商品ID")
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False, comment="商品数量")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False, comment="更新时间")


class CartItemAdd(BaseModel):
    """
    添加购物车项请求模型
    
    用于验证添加购物车项时提交的数据。
    
    Attributes:
        product_id: 商品ID（必须大于0）
        quantity: 商品数量（默认1，至少1）
    """
    product_id: int = Field(gt=0, description="商品ID")
    quantity: int = Field(default=1, ge=1, description="商品数量")


class CartItemUpdate(BaseModel):
    """
    更新购物车项请求模型
    
    用于验证更新购物车项数量时提交的数据。
    
    Attributes:
        quantity: 商品数量（至少1）
    """
    quantity: int = Field(ge=1, description="商品数量")
