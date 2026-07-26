# app/routes/location_routes.py
from fastapi import APIRouter, Depends
from app.services.location_service import LocationService
from app.schemas.location_schema import StaticPathsResponse
from app.dependencies import get_location_service  # Dependency provider

router = APIRouter(prefix="", tags=["Locations"])


@router.get("/", response_model=StaticPathsResponse, response_model_exclude_none=True)
async def get_static_paths(
    service: LocationService = Depends(get_location_service),
):
    """Returns all geographic slugs pre-formatted for Astro's getStaticPaths."""
    return await service.get_static_paths_data()