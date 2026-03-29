from sqlmodel import SQLModel, Field
from typing import Optional

class MenuItemBase(SQLModel):
    name: str
    price: float
    category: str
    restaurant_id: int

class MenuItem(MenuItemBase, table=True):
    __tablename__ = "menu_items"
    id: Optional[int] = Field(default=None, primary_key=True)

class MenuItemCreate(MenuItemBase):
    pass

class MenuItemResponse(MenuItemBase):
    id: int