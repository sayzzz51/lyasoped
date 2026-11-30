from fastapi import APIRouter, HTTPException
from db import TDB, DB
from typing import List, Dict
from schemas import Product, ProductCreate, ProductUpdate
from models import ProductsORM, OrdersORM
from dependencies import Pagination, CheckProduct, CheckUser, CheckEmployee
from sqlalchemy import select, func, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
import asyncio

router = APIRouter(prefix="/products", tags=["products"])

@router.get("")
async def get_all_production(db: TDB, page: Pagination) -> List[Product]:
    response = await db.scalars(select(ProductsORM)
    .order_by(ProductsORM.id.asc())
    .limit(page.limit)
    .offset(page.offset))
    return response.all()


@router.post("", status_code=201)
async def create_product(db: TDB, data: ProductCreate, user: CheckEmployee) -> Product:
    if user.role != "employee":
        raise HTTPException(403)
    try:
        new_product = ProductsORM(**data.model_dump())
        db.add(new_product)
        await db.commit()
        await db.refresh(new_product)
        return new_product
    except IntegrityError:
        db.rollback()
        raise HTTPException(409)


@router.get("/{product_id}")
async def get_product_by_id(db: TDB, product: CheckProduct) -> Product:
    return product


@router.patch("/{product_id}")
async def edit_product_by_id(db: TDB, data: ProductUpdate, product: CheckProduct, user: CheckEmployee) -> Product:
    if user.role != "employee":
        raise HTTPException(403)
    updates = data.model_dump(exclude_unset=True)
    try:
        for key, value in updates.items():
            setattr(product, key, value)
        await db.commit()
        await db.refresh(product)
        return product
    except IntegrityError:
        await db.rollback()
        raise HTTPException(409)









