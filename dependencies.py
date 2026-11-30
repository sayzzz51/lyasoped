from typing import Annotated
from pydantic import BaseModel, Field
from fastapi import Query, Path, Depends, HTTPException
import asyncio
from db import TDB
from models import ProductsORM, OrdersORM, UsersORM
from schemas import Status, UserRead
from authx import TokenPayload, AuthXConfig, AuthX
from pwdlib import PasswordHash
import os 
from dotenv import load_dotenv
from sqlalchemy import select


load_dotenv()
cfg = AuthXConfig(JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY"), JWT_TOKEN_LOCATION=["headers"])
auth = AuthX(config=cfg)

password_hasher = PasswordHash.recommended()

class PaginationParams(BaseModel):
    limit: Annotated[int, Field(ge=5, le=100)] = 20
    offset: Annotated[int, Field(ge=0)] = 0

Pagination = Annotated[PaginationParams, Query()]


async def get_prod_by_id(db: TDB, product_id: Annotated[int, Path(ge=1)]) -> ProductsORM:
    product = await db.get(ProductsORM, product_id)
    if product is None:
        raise HTTPException(404)
    return product

CheckProduct = Annotated[ProductsORM, Depends(get_prod_by_id)]

async def get_order_by_id(db: TDB, order_id: Annotated[int, Path(ge=1)]) -> OrdersORM:
    order = await db.get(OrdersORM, order_id)
    if order is None:
        raise HTTPException(404)
    return order

CheckOrder = Annotated[OrdersORM, Depends(get_order_by_id)]


class FilterParams(BaseModel):
    status: Status | None = None

Filter = Annotated[FilterParams, Query()]


async def get_current_user(db: TDB, payload: Annotated[TokenPayload, Depends(auth.access_token_required)]) -> UsersORM:
    checking_user = await db.scalars(select(UsersORM).where(UsersORM.id == int(payload.sub)))
    checking_user = checking_user.one_or_none()
    if checking_user is None: 
        raise HTTPException(401)
    return checking_user

CheckUser = Annotated[UsersORM, Depends(get_current_user)]

async def check_user_role(db: TDB, user: CheckUser) -> UsersORM:
    if user.role != "emloyee":
        raise HTTPException(403)
    return user

CheckEmployee = Annotated[UsersORM, Depends(check_user_role)]