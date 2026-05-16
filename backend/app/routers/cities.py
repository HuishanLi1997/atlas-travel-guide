from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud, schemas

router = APIRouter(prefix="/cities", tags=["cities"])


@router.get("/", response_model=List[schemas.CityOut])
def list_cities(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_cities(db, skip=skip, limit=limit)


@router.get("/hot", response_model=List[schemas.CityOut])
def hot_cities(limit: int = 6, db: Session = Depends(get_db)):
    return crud.get_hot_cities(db, limit=limit)


@router.get("/{city_id}", response_model=schemas.CityOut)
def get_city(city_id: int, db: Session = Depends(get_db)):
    return crud.get_city_by_id(db, city_id)
