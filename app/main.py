# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import country_route, state_route, city_route, gold_route, slug_route, location_route
from app.core.config import settings

app = FastAPI(title="Gold Rate API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(country_route.router, prefix="/location", tags=["Countries"])
app.include_router(state_route.router, prefix="/location", tags=["state"])
app.include_router(city_route.router, prefix="/location", tags=["city"])
app.include_router(gold_route.router, prefix="/metals", tags=["gold"])
app.include_router(slug_route.router, prefix="/slugs", tags=["slug"])
app.include_router(location_route.router, prefix="/static-paths")

@app.get("/")
async def root():
    return {"message": "Gold Rate API is running"}
