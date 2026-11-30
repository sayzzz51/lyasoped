from fastapi import FastAPI
from routers import products, orders, service
from contextlib import asynccontextmanager
from db import Base, test_engine

app = FastAPI()


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with test_engine.begin() as conn:
        await conn.run(Base.metadata.create_all)
    yield 
    await test_engine.dispose()


app = FastAPI(lifespan=lifespan)

app = FastAPI()

app.include_router(products.router)
app.include_router(orders.router)
app.include_router(service.router)
