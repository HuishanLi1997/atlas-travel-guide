from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app import crud, schemas

router = APIRouter(prefix="/attractions", tags=["attractions"])


@router.get("/", response_model=List[schemas.AttractionOut])
def list_attractions(city_id: int = None, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    attractions = crud.get_attractions(db, city_id=city_id, skip=skip, limit=limit)
    result = []
    for attr in attractions:
        data = schemas.AttractionOut.model_validate(attr)
        data.city_name = attr.city.name if attr.city else None
        result.append(data)
    return result


@router.get("/{attraction_id}", response_model=schemas.AttractionOut)
def get_attraction(attraction_id: int, db: Session = Depends(get_db)):
    attr = crud.get_attraction_by_id(db, attraction_id)
    data = schemas.AttractionOut.model_validate(attr)
    data.city_name = attr.city.name if attr.city else None
    return data
