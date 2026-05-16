from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, or_
from typing import List, Optional
from app import models, schemas


def create_city(db: Session, city: schemas.CityCreate):
    db_city = models.City(**city.model_dump())
    db.add(db_city)
    db.commit()
    db.refresh(db_city)
    return db_city


def get_cities(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.City).offset(skip).limit(limit).all()


def get_city_by_id(db: Session, city_id: int):
    return db.query(models.City).filter(models.City.id == city_id).first()


def get_city_by_name(db: Session, name: str):
    return db.query(models.City).filter(models.City.name == name).first()


def create_attraction(db: Session, attraction: schemas.AttractionCreate):
    db_attr = models.Attraction(**attraction.model_dump())
    db.add(db_attr)
    db.commit()
    db.refresh(db_attr)
    return db_attr


def get_attractions(db: Session, city_id: Optional[int] = None, skip: int = 0, limit: int = 100):
    query = db.query(models.Attraction)
    if city_id:
        query = query.filter(models.Attraction.city_id == city_id)
    return query.offset(skip).limit(limit).all()


def get_attraction_by_id(db: Session, attraction_id: int):
    return db.query(models.Attraction).filter(models.Attraction.id == attraction_id).first()


def create_guide(db: Session, guide: schemas.GuideCreate):
    guide_data = guide.model_dump(exclude={"attraction_ids", "pitfalls"})
    db_guide = models.Guide(**guide_data)
    
    if guide.attraction_ids:
        attractions = db.query(models.Attraction).filter(
            models.Attraction.id.in_(guide.attraction_ids)
        ).all()
        db_guide.attractions = attractions
    
    db.add(db_guide)
    db.commit()
    db.refresh(db_guide)
    
    for pitfall_content in guide.pitfalls:
        db_pitfall = models.Pitfall(content=pitfall_content, guide_id=db_guide.id)
        db.add(db_pitfall)
    
    db.commit()
    db.refresh(db_guide)
    return db_guide


def get_guide(db: Session, guide_id: int):
    return db.query(models.Guide).options(
        joinedload(models.Guide.attractions).joinedload(models.Attraction.city),
        joinedload(models.Guide.pitfalls)
    ).filter(models.Guide.id == guide_id).first()


def increment_guide_view(db: Session, guide_id: int):
    guide = db.query(models.Guide).filter(models.Guide.id == guide_id).first()
    if guide:
        guide.view_count += 1
        db.commit()
    return guide


def search_guides(
    db: Session,
    q: Optional[str] = None,
    city_id: Optional[int] = None,
    min_authenticity: Optional[float] = None,
    has_pitfall: Optional[bool] = None,
    sort_by: str = "authenticity",
    skip: int = 0,
    limit: int = 20
):
    query = db.query(models.Guide).options(
        joinedload(models.Guide.attractions).joinedload(models.Attraction.city),
        joinedload(models.Guide.pitfalls)
    )
    
    if q:
        search = f"%{q}%"
        query = query.filter(
            or_(
                models.Guide.title.like(search),
                models.Guide.content.like(search),
                models.Guide.tags.like(search),
            )
        )
    
    if city_id:
        query = query.join(models.Guide.attractions).filter(
            models.Attraction.city_id == city_id
        )
    
    if min_authenticity is not None:
        query = query.filter(models.Guide.authenticity_score >= min_authenticity)
    
    if has_pitfall is not None:
        if has_pitfall:
            query = query.filter(models.Guide.is_pitfall_heavy == 1)
        else:
            query = query.filter(models.Guide.is_pitfall_heavy == 0)
    
    if sort_by == "authenticity":
        query = query.order_by(models.Guide.authenticity_score.desc())
    elif sort_by == "newest":
        query = query.order_by(models.Guide.created_at.desc())
    elif sort_by == "popular":
        query = query.order_by(models.Guide.view_count.desc())
    else:
        query = query.order_by(models.Guide.authenticity_score.desc())
    
    return query.offset(skip).limit(limit).all()


def get_hot_cities(db: Session, limit: int = 6):
    return db.query(models.City).order_by(models.City.hot_score.desc()).limit(limit).all()


def get_pitfall_guides(db: Session, limit: int = 5):
    return db.query(models.Guide).options(
        joinedload(models.Guide.attractions).joinedload(models.Attraction.city),
        joinedload(models.Guide.pitfalls)
    ).filter(models.Guide.is_pitfall_heavy == 1).order_by(
        models.Guide.authenticity_score.desc()
    ).limit(limit).all()
