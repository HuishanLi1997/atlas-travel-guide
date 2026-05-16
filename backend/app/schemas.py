from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime


class CityBase(BaseModel):
    name: str
    province: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    hot_score: int = 0


class CityCreate(CityBase):
    pass


class CityOut(CityBase):
    model_config = ConfigDict(from_attributes=True)
    id: int


class AttractionBase(BaseModel):
    name: str
    city_id: int
    description: Optional[str] = None
    category: Optional[str] = None
    avg_rating: float = 0.0
    image_url: Optional[str] = None


class AttractionCreate(AttractionBase):
    pass


class AttractionOut(AttractionBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    city_name: Optional[str] = None


class PitfallBase(BaseModel):
    content: str
    severity: int = 1


class PitfallCreate(PitfallBase):
    guide_id: int


class PitfallOut(PitfallBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    guide_id: int


class GuideBase(BaseModel):
    title: str
    content: str
    summary: Optional[str] = None
    source_platform: Optional[str] = None
    source_url: Optional[str] = None
    author: Optional[str] = None
    authenticity_score: float = 50.0
    is_pitfall_heavy: int = 0
    tags: Optional[str] = None
    view_count: int = 0


class GuideCreate(GuideBase):
    attraction_ids: List[int] = []
    pitfalls: List[str] = []


class GuideOut(GuideBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime
    attractions: List[AttractionOut] = []
    pitfalls: List[PitfallOut] = []


class SearchQuery(BaseModel):
    q: Optional[str] = None
    city_id: Optional[int] = None
    min_authenticity: Optional[float] = None
    has_pitfall: Optional[bool] = None
    sort_by: Optional[str] = "authenticity"
