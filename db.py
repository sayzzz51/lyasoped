import os
from typing import Annotated
from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession


load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL").replace("postgres://","postgresql+psycopg://")

engine = create_async_engine(DATABASE_URL, echo=True)
SessionLocal = async_sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

async def get_db():
    async with SessionLocal() as sess:
        yield sess

DB = Annotated[AsyncSession, Depends(get_db)]



TEST_DATABASE_URL = os.getenv("TEST_DATABASE_URL").replace("postgres://","postgresql+psycopg://")

test_engine = create_async_engine(TEST_DATABASE_URL, echo=True)
TestSessionLocal = async_sessionmaker(bind=test_engine, expire_on_commit=False)

async def get_test_db():
    async with TestSessionLocal() as sess:
        yield sess

TDB = Annotated[AsyncSession, Depends(get_test_db)]



