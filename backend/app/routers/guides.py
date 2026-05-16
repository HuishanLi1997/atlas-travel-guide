from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app import crud, schemas

router = APIRouter(prefix="/guides", tags=["guides"])


@router.post("/", response_model=schemas.GuideOut)
def create_guide(guide: schemas.GuideCreate, db: Session = Depends(get_db)):
    return crud.create_guide(db, guide)


@router.get("/search", response_model=List[schemas.GuideOut])
def search_guides(
    q: Optional[str] = None,
    city_id: Optional[int] = None,
    min_authenticity: Optional[float] = None,
    has_pitfall: Optional[bool] = None,
    sort_by: Optional[str] = "authenticity",
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    return crud.search_guides(
        db, q=q, city_id=city_id, min_authenticity=min_authenticity,
        has_pitfall=has_pitfall, sort_by=sort_by, skip=skip, limit=limit
    )


@router.get("/pitfalls", response_model=List[schemas.GuideOut])
def get_pitfall_guides(limit: int = 5, db: Session = Depends(get_db)):
    return crud.get_pitfall_guides(db, limit=limit)


@router.get("/{guide_id}", response_model=schemas.GuideOut)
def get_guide(guide_id: int, db: Session = Depends(get_db)):
    crud.increment_guide_view(db, guide_id)
    return crud.get_guide(db, guide_id)
