# app/main.py
from fastapi import FastAPI
# app/main.py
from fastapi.middleware.cors import CORSMiddleware
# from app.api.routes.location_route import router as location_route
from app.api.routes import country_route, state_route, city_route, gold_route, slug_route

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4321"],  # Astro dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app = FastAPI(title="Gold Rate API", version="1.0.0")

app.include_router(country_route.router, prefix="/location", tags=["country"])
app.include_router(state_route.router, prefix="/location", tags=["state"])
app.include_router(city_route.router, prefix="/location", tags=["city"])
app.include_router(gold_route.router, prefix="/metals", tags=["gold"])
app.include_router(slug_route.router, prefix="/slugs", tags=["slug"])

@app.get("/")
async def root():
    return {"message": "Gold Rate API is running"}
