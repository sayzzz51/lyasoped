from sqlalchemy import String, ForeignKey, CheckConstraint, Numeric, UniqueConstraint, DateTime, func, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db import Base, engine, test_engine
from datetime import datetime
from decimal import Decimal
from typing import List

class ProductsORM(Base):
    __tablename__ = "products"
    __table_args__= (
        CheckConstraint("price > 0"),
        CheckConstraint("stock >= 0")
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(200), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10,2), nullable=False)
    stock: Mapped[int] = mapped_column(nullable=False)


class OrderProductsORM(Base):
    __tablename__ = "order_products"
    __table_args__ = (
        CheckConstraint("count > 0"),
        UniqueConstraint("order_id", "product_id")
        )
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="RESTRICT"))
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"))
    unit_name: Mapped[str] = mapped_column(String(200), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10,2), nullable=False)
    count: Mapped[int] = mapped_column(nullable=False)
    order: Mapped[OrdersORM] = relationship(back_populates="items")


class OrdersORM(Base):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("status IN ('created', 'packing', 'ready', 'delivering', 'delivered')"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(10,2), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    address: Mapped[str] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(nullable=False, default="created") 
    items: Mapped[List[OrderProductsORM]] = relationship(back_populates="order")


class UsersORM(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('client', 'employee')"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    hash_password: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(50), default="client", nullable=False)