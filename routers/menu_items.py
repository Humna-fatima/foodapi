from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from database import get_session
from schemas.menu_item import MenuItem, MenuItemCreate, MenuItemResponse

router = APIRouter(prefix="/menu-items", tags=["Menu Items"])

@router.get("/", response_model=List[MenuItemResponse])
def get_all_items(session: Session = Depends(get_session)):
    return session.exec(select(MenuItem)).all()

@router.get("/{item_id}", response_model=MenuItemResponse)
def get_item(item_id: int, session: Session = Depends(get_session)):
    item = session.get(MenuItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@router.get("/restaurant/{restaurant_id}", 
            response_model=List[MenuItemResponse])
def get_items_by_restaurant(restaurant_id: int, 
                            session: Session = Depends(get_session)):
    items = session.exec(
        select(MenuItem).where(MenuItem.restaurant_id == restaurant_id)
    ).all()
    return items

@router.post("/", response_model=MenuItemResponse)
def create_item(item: MenuItemCreate, 
                session: Session = Depends(get_session)):
    db_item = MenuItem.model_validate(item)
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item

@router.delete("/{item_id}")
def delete_item(item_id: int, session: Session = Depends(get_session)):
    item = session.get(MenuItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    session.delete(item)
    session.commit()
    return {"message": "Menu item deleted!"}