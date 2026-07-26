from typing import List
from fastapi import APIRouter, Depends, status

from app.dependencies import get_city_service
from app.schemas.city_schema import CityCreate, CityResponse, CityUpdate
from app.services.city_service import CityService

router = APIRouter(prefix="/cities", tags=["Cities"])

# --- CRUD Endpoints ---


@router.get("", response_model=List[CityResponse])
async def get_all(
    service: CityService = Depends(get_city_service),
):
    return await service.get_all()


@router.post("", response_model=CityResponse, status_code=status.HTTP_201_CREATED)
async def create(
    payload: CityCreate,
    service: CityService = Depends(get_city_service),
):
    return await service.create(name=payload.name, state_id=payload.state_id)


# --- Specialized Lookups (placed before {city_id} to prevent path conflicts) ---


@router.get("/slug/{slug}", response_model=CityResponse)
async def get_city_by_slug(
    slug: str,
    service: CityService = Depends(get_city_service),
):
    return await service.fetch_city_by_slug(slug)


@router.get("/state/{state_slug}", response_model=List[CityResponse])
async def get_cities_by_state_slug(
    state_slug: str,
    service: CityService = Depends(get_city_service),
):
    return await service.fetch_cities_by_state_slug(state_slug)


# --- ID-based Endpoints ---


@router.get("/{city_id}", response_model=CityResponse)
async def get_by_id(
    city_id: int,
    service: CityService = Depends(get_city_service),
):
    return await service.get_by_id(city_id)


@router.put("/{city_id}", response_model=CityResponse)
async def update(
    city_id: int,
    payload: CityUpdate,
    service: CityService = Depends(get_city_service),
):
    return await service.update(city_id=city_id, name=payload.name)


@router.delete("/{city_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove(
    city_id: int,
    service: CityService = Depends(get_city_service),
):
    await service.remove(city_id)
    return None