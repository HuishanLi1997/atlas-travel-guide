from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

guide_attraction = Table(
    "guide_attraction",
    Base.metadata,
    Column("guide_id", Integer, ForeignKey("guides.id"), primary_key=True),
    Column("attraction_id", Integer, ForeignKey("attractions.id"), primary_key=True),
)


class City(Base):
    __tablename__ = "cities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True, nullable=False)
    province = Column(String(50))
    description = Column(Text)
    image_url = Column(String(500))
    hot_score = Column(Integer, default=0)

    attractions = relationship("Attraction", back_populates="city")


class Attraction(Base):
    __tablename__ = "attractions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), index=True, nullable=False)
    city_id = Column(Integer, ForeignKey("cities.id"))
    description = Column(Text)
    category = Column(String(50))
    avg_rating = Column(Float, default=0.0)
    image_url = Column(String(500))

    city = relationship("City", back_populates="attractions")
    guides = relationship("Guide", secondary=guide_attraction, back_populates="attractions")


class Guide(Base):
    __tablename__ = "guides"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text)
    source_platform = Column(String(50))
    source_url = Column(String(500))
    author = Column(String(100))
    authenticity_score = Column(Float, default=50.0)
    is_pitfall_heavy = Column(Integer, default=0)
    tags = Column(String(500))
    view_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    attractions = relationship("Attraction", secondary=guide_attraction, back_populates="guides")
    pitfalls = relationship("Pitfall", back_populates="guide")


class Pitfall(Base):
    __tablename__ = "pitfalls"

    id = Column(Integer, primary_key=True, index=True)
    guide_id = Column(Integer, ForeignKey("guides.id"))
    content = Column(Text, nullable=False)
    severity = Column(Integer, default=1)

    guide = relationship("Guide", back_populates="pitfalls")
