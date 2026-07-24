from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dependencies import get_city_service
from app.services.city_service import CityService

router = APIRouter()

# --- CRUD Endpoints ---

@router.get("/cities")
async def get_all(service: CityService = Depends(get_city_service)
):
    return await service.get_all()

@router.post("/cities")
async def create(
    name: str,
    state_id: int,
    service: CityService = Depends(get_city_service)
):
    return await service.create(name, state_id)


@router.get("/cities/{city_id}")
async def get_by_id(
    city_id: int,
    service: CityService = Depends(get_city_service)
):
    return await service.get_by_id(city_id)


@router.put("/cities/{city_id}")
async def update(
    city_id: int,
    name: str,
    service: CityService = Depends(get_city_service)
):
    return await service.update(city_id, name)


@router.delete("/cities/{city_id}")
async def remove(
    city_id: int,
    service: CityService = Depends(get_city_service)
):
    return await service.remove(city_id)


# --- Website Scenario ---
@router.get("/cities/slug/{slug}")
async def get_city_by_slug(
    slug: str,
    service: CityService = Depends(get_city_service)
):
    return await service.fetch_city_by_slug(slug)


# --- Cascade: Cities by state slug ---
@router.get("/cities/state/{state_slug}")
async def get_cities_by_state_slug(
    state_slug: str,
    service: CityService = Depends(get_city_service)
):
    return await service.fetch_cities_by_state_slug(state_slug)
