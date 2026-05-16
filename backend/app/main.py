from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routers import cities, attractions, guides

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Travel Guide API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "https://atlas-ai.top", "https://www.atlas-ai.top"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(cities.router)
app.include_router(attractions.router)
app.include_router(guides.router)


@app.get("/")
def root():
    return {"message": "Travel Guide API is running"}
