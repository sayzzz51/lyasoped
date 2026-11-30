from typing import Annotated, Literal, List, Dict
from pydantic import BaseModel, ConfigDict
from pydantic import Field
from decimal import Decimal
from datetime import datetime


#Products
class ProductBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: Annotated[str, Field(max_length=200, str_strip_whitespace=False, min_length=1)] 
    category: Annotated[str, Field(max_length=200,  str_strip_whitespace=False, min_length=1)]
    price: Annotated[Decimal, Field(max_digits=10, decimal_places=2, ge=0)]
    stock: Annotated[int, Field(ge=0)]

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: Annotated[str, Field(max_length=200,  str_strip_whitespace=False, min_length=1)] | None = None
    category: Annotated[str, Field(max_length=200,  str_strip_whitespace=False, min_length=1)] | None = None
    price: Annotated[Decimal, Field(max_digits=10, decimal_places=2, gt=0)] | None = None
    stock: Annotated[int, Field(ge=0)] | None = None 

class Product(ProductBase):
    id: Annotated[int, Field(ge=1)]


### Orders
Status = Literal['created', 'packing', 'ready', 'delivering', 'delivered']

transitions = {
    "created": "packing",
    "packing": "ready",
    "ready": "delivering",
    "delivering": "delivered"
}

class OrderProducts(BaseModel):
        order_id: Annotated[int, Field(ge=1)]
        product_id: Annotated[int, Field(ge=1)]
        unit_name: Annotated[str, Field(max_length=200, str_strip_whitespace=False, min_length=1)]
        unit_price: Annotated[Decimal, Field(max_digits=10, decimal_places=2, gt=0)] 
        count: Annotated[int, Field(ge=0)]  

class OrderBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    total: Annotated[Decimal, Field(max_digits=10, decimal_places=2, ge=0)]
    created_at: Annotated[datetime, Field()]
    address: Annotated[str, Field(max_length=300,  str_strip_whitespace=False, min_length=1)]
    status: Status

class OrderItems(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    product_id: Annotated[int, Field(ge=1)]
    count: Annotated[int, Field(ge=1)]

class OrderPost(BaseModel):
    model_config = ConfigDict(from_attributes=True)
        
    address: Annotated[str, Field(max_length=300,  str_strip_whitespace=False, min_length=1)]
    items: Annotated[list[OrderItems], Field(min_length=1)]

    
class OrderUpdate(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    status: Status 


class Order(OrderBase):
    id: Annotated[int, Field(ge=1)]


class OrderWIthProducts(OrderBase):
    items: List[OrderProducts]


### Clients
Role = Literal["client", "employee"]
class UserCreate(BaseModel):
    login: Annotated[str, Field( min_length=2, max_length=50)]
    password: Annotated[str, Field(min_length=8, max_length=50)]


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: Annotated[int, Field(ge=1)]
    login: Annotated[str, Field( min_length=2, max_length=50)]
    role: Role 





