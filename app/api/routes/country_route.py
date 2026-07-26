from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.country_repository import CountryRepository
from app.services.country_service import CountryService
from app.schemas.country_schema import CountryResponse
from app.dependencies import get_country_service

router = APIRouter(prefix="/countries", tags=["Countries"])


# def get_country_service(db: AsyncSession = Depends(get_db)) -> CountryService:
#     repository = CountryRepository(db)
#     return CountryService(repository)


@router.get("/sluglist", response_model=list[str])
async def get_slug_list(
    service: CountryService = Depends(get_country_service),
):
    """
    Returns a flat array of slug strings.
    Fast, lightweight endpoint for dropdowns, sitemaps, and static path generation.
    """
    return await service.fetch_slug_list()


@router.get("", response_model=list[CountryResponse])
async def get_countries(
    service: CountryService = Depends(get_country_service),
):
    """Fetches a list of all countries with basic info only."""
    return await service.fetch_all_countries()


@router.get("/slug/{slug}", response_model=CountryResponse)
async def get_country_by_slug(
    slug: str,
    service: CountryService = Depends(get_country_service),
):
    """Fetches basic details for a single country by slug."""
    country = await service.fetch_country_by_slug(slug)
    if not country:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Country with slug '{slug}' not found",
        )
    return country