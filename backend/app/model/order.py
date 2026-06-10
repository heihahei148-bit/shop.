"""
订单模型模块

定义订单相关的数据库模型和数据验证模型。
"""
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field
from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.config.database import Base


class Order(Base):
    """
    订单数据库模型
    
    对应数据库表: orders
    
    Attributes:
        id: 订单ID（主键）
        order_no: 订单号（唯一）
        user_id: 用户ID（外键）
        total_amount: 订单总金额
        status: 订单状态（pending-待支付/paid-已支付/shipped-已发货/completed-已完成/cancelled-已取消）
        receiver_name: 收货人姓名
        receiver_phone: 收货手机号
        receiver_address: 收货地址
        created_at: 创建时间
        updated_at: 更新时间
    """
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="订单ID")
    order_no: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False, comment="订单号")
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True, comment="用户ID")
    total_amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, comment="订单总金额")
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False, comment="订单状态")
    receiver_name: Mapped[str] = mapped_column(String(50), nullable=False, comment="收货人")
    receiver_phone: Mapped[str] = mapped_column(String(20), nullable=False, comment="收货手机号")
    receiver_address: Mapped[str] = mapped_column(String(255), nullable=False, comment="收货地址")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False, comment="更新时间")


class OrderItem(Base):
    """
    订单明细数据库模型
    
    对应数据库表: order_items
    
    存储订单中每个商品的快照信息，避免商品信息变更影响历史订单。
    
    Attributes:
        id: 订单明细ID（主键）
        order_id: 订单ID（外键）
        product_id: 商品ID（外键）
        product_name: 商品名称快照
        product_price: 商品价格快照
        quantity: 购买数量
        subtotal: 小计金额
        created_at: 创建时间
    """
    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="订单明细ID")
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=False, index=True, comment="订单ID")
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False, index=True, comment="商品ID")
    product_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="商品名称快照")
    product_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, comment="商品价格快照")
    quantity: Mapped[int] = mapped_column(Integer, nullable=False, comment="购买数量")
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, comment="小计金额")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False, comment="创建时间")


class OrderCreate(BaseModel):
    """
    创建订单请求模型
    
    用于验证创建订单时提交的数据。
    
    Attributes:
        receiver_name: 收货人姓名（1-50字符）
        receiver_phone: 收货手机号（5-20字符）
        receiver_address: 收货地址（5-255字符）
    """
    receiver_name: str = Field(min_length=1, max_length=50, description="收货人")
    receiver_phone: str = Field(min_length=5, max_length=20, description="收货手机号")
    receiver_address: str = Field(min_length=5, max_length=255, description="收货地址")


class OrderStatusUpdate(BaseModel):
    """
    更新订单状态请求模型
    
    用于验证更新订单状态时提交的数据。
    
    Attributes:
        status: 订单状态（pending/paid/shipped/completed/cancelled）
    """
    status: Literal["pending", "paid", "shipped", "completed", "cancelled"] = Field(description="订单状态")
