from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from database import get_session
from schemas.restaurant import Restaurant, RestaurantCreate, RestaurantResponse

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])

@router.get("/", response_model=List[RestaurantResponse])
def get_all_restaurants(session: Session = Depends(get_session)):
    return session.exec(select(Restaurant)).all()

@router.get("/{restaurant_id}", response_model=RestaurantResponse)
def get_restaurant(restaurant_id: int, session: Session = Depends(get_session)):
    restaurant = session.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

@router.post("/", response_model=RestaurantResponse)
def create_restaurant(restaurant: RestaurantCreate, 
                      session: Session = Depends(get_session)):
    db_restaurant = Restaurant.model_validate(restaurant)
    session.add(db_restaurant)
    session.commit()
    session.refresh(db_restaurant)
    return db_restaurant

@router.delete("/{restaurant_id}")
def delete_restaurant(restaurant_id: int, 
                      session: Session = Depends(get_session)):
    restaurant = session.get(Restaurant, restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    session.delete(restaurant)
    session.commit()
    return {"message": "Restaurant deleted!"}