from sqlmodel import SQLModel, Field
from typing import Optional

class RestaurantBase(SQLModel):
    name: str
    cuisine: str
    city: str
    rating: float

class Restaurant(RestaurantBase, table=True):
    __tablename__ = "restaurants"
    id: Optional[int] = Field(default=None, primary_key=True)

class RestaurantCreate(RestaurantBase):
    pass

class RestaurantResponse(RestaurantBase):
    id: int