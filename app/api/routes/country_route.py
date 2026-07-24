from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dependencies import get_country_service
from app.services.country_service import CountryService

router = APIRouter()

# --- CRUD Endpoints ---
@router.get("/countries")
async def get_all(
    service: CountryService = Depends(get_country_service)
):
    return await service.get_all()


@router.post("/countries")
async def create(
    name: str,
    service: CountryService = Depends(get_country_service)
):
    return await service.create(name)


@router.get("/countries/{country_id}")
async def get_by_id(
    country_id: int,
    service: CountryService = Depends(get_country_service)
):
    return await service.get_by_id(country_id)


@router.put("/countries/{country_id}")
async def update(
    country_id: int,
    name: str,
    service: CountryService = Depends(get_country_service)
):
    return await service.update(country_id, name)


@router.delete("/countries/{country_id}")
async def remove(
    country_id: int,
    service: CountryService = Depends(get_country_service)
):
    return await service.remove(country_id)


# --- Website Scenario ---
@router.get("/countries/slug/{slug}")
async def get_country_by_slug(
    slug: str,
    service: CountryService = Depends(get_country_service)
):
    return await service.fetch_country_by_slug(slug)
