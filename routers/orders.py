from fastapi import APIRouter, HTTPException, Path, Header
from db import TDB, DB
from typing import List, Dict, Annotated
from schemas import Order, OrderPost, OrderUpdate, Status, transitions, OrderWIthProducts
from models import ProductsORM, OrdersORM, OrderProductsORM
from dependencies import Pagination, CheckProduct, CheckOrder, Filter, CheckUser, CheckEmployee
from sqlalchemy import select, func, or_, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
import asyncio


router = APIRouter(prefix="/orders", tags=["orders"])


    
@router.get("")
async def get_orders(db: TDB, page: Pagination, filter: Filter, user: CheckUser) -> List[Order]:
    response = select(OrdersORM)
    if filter.status is not None:
        response = response.where(OrdersORM.status == filter.status)
    if user.role != "employee":
        response = response.where((OrdersORM.user_id == user.id))
    response = (response.order_by(OrdersORM.created_at.asc(), OrdersORM.id.asc())
                .limit(page.limit)
                .offset(page.offset))
    result = await db.scalars(response)
    return result.all()
    


@router.post("", status_code=201)
async def post_order(db: TDB, data: OrderPost, user: CheckUser) -> Order:
    new_order = OrdersORM(**data.model_dump(exclude={"items"}))
    new_order.total = 0
    new_order.user_id = user.id

    db.add(new_order)
    await db.flush()

    order_items_id = set()

    for item in data.items:
        product = await db.scalars(select(ProductsORM).where(ProductsORM.id == item.product_id))
        product = product.one_or_none()
        if product is None:
            await db.rollback()
            raise HTTPException(status_code=404, detail="Продукт не найден!")
        new_order.total += item.count * product.price
        connection = OrderProductsORM(product_id=item.product_id, unit_name=product.name, 
        unit_price=product.price, count=item.count, order_id=new_order.id)

        if item.product_id not in order_items_id:
            order_items_id.add(item.product_id)
        else:
            await db.rollback()
            raise HTTPException(status_code=422, detail="Нельзя передавать 1 товар в нескольких позициях заказа")
            
        stock_down = await db.scalars(update(ProductsORM)
        .values(stock=ProductsORM.stock - item.count)
        .where(item.product_id == ProductsORM.id, ProductsORM.stock >= item.count)
        .returning(ProductsORM.id))
        stock_down = stock_down.one_or_none()
        if stock_down is None:
            await db.rollback()
            raise HTTPException(status_code=409, detail="Товара нет в наличии")
        
        db.add(connection)
    await db.commit()
    await db.refresh(new_order)

    return new_order


@router.patch("/{order_id}/status")
async def edit_order_by_id(db: TDB, order: CheckOrder, data: OrderUpdate, 
user: CheckEmployee) -> Order:
    if data.status != order.status and data.status == transitions.get(order.status):
        setattr(order, "status", data.status)
        await db.commit()
        await db.refresh(order)
        return order
    else: 
        raise HTTPException(409)    


@router.get("/{order_id}")
async def get_order_by_id(db: TDB, order_id: Annotated[int, Path(ge=1)], user: CheckUser) -> OrderWIthProducts:
    response = await db.scalars(select(OrdersORM).options(selectinload(OrdersORM.items)).where(OrdersORM.id == order_id))
    response = response.one_or_none()
    if response is None:
        raise HTTPException(404)
    if user.id != response.user_id and user.role != "employee":
        raise HTTPException(403)
    return response

