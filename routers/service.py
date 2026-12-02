from fastapi import APIRouter, HTTPException, Depends, Response
from schemas import UserCreate, UserRead
from models import UsersORM 
from dependencies import CheckUser
from pwdlib import PasswordHash
from db import TDB
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select
from auth import cfg, auth, password_hasher
from authx import TokenPayload
from typing import Annotated



router = APIRouter( tags=["service"])


@router.get("/health", status_code=200)
async def get_health():
    return "Server is online"


@router.post("/auth", status_code=201)
async def post_user(db: TDB, data: UserCreate) -> UserRead:
    new_user = UsersORM(login = data.login)
    new_user.hash_password = password_hasher.hash(data.password)
    try: 
        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        return new_user
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Такой логин уже существует")


@router.post("/auth/login")
async def login(db: TDB, data: UserCreate, response: Response) :
    user = await db.scalars(select(UsersORM).where(UsersORM.login == data.login))
    user = user.one_or_none()

    if user is None or not password_hasher.verify(data.password, user.hash_password):
        raise HTTPException(401, detail="Неверный логин или пароль")
    token = auth.create_access_token(uid=str(user.id))
    return token


@router.get("/me")
async def who_is_me(db: TDB, payload: Annotated[TokenPayload, Depends(auth.access_token_required)]) -> UserRead:
    user_id = int(payload.sub)
    find_user = await db.scalars(select(UsersORM).where(UsersORM.id == user_id))
    find_user = find_user.one_or_none()
    if find_user is None:
        raise HTTPException(status_code=401, detail="Пользователь не найден")
    return find_user


@router.post("/logout")
async def logout(response: Response, data: UserCreate) -> str:
    auth.unset_cookies(response)
    return "Вы вышли из аккаунта"    