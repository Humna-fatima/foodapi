from sqlmodel import SQLModel, Field
from typing import Optional

class OrderBase(SQLModel):
    item_id: int
    customer_name: str
    quantity: int
    special_request: Optional[str] = None

class Order(OrderBase, table=True):
    __tablename__ = "orders"
    id: Optional[int] = Field(default=None, primary_key=True)

class OrderCreate(OrderBase):
    pass

class OrderResponse(OrderBase):
    id: int