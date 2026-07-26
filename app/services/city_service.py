from typing import List, Optional
from fastapi import HTTPException, status

from app.db.models.city import City
from app.repositories.city_repository import CityRepository
from app.services.state_service import StateService


class CityService:
    def __init__(
        self,
        repo: CityRepository,
        state_service: Optional[StateService] = None,
    ):
        self.repo = repo
        self.state_service = state_service

    # --- CRUD Operations ---

    async def get_all(self) -> List[City]:
        return await self.repo.get_all()

    async def create(self, name: str, state_id: int) -> City:
        city = await self.repo.create(name=name, state_id=state_id)
        if not city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Parent State with ID {state_id} not found.",
            )
        return city

    async def get_by_id(self, city_id: int) -> City:
        city = await self.repo.get_by_id(city_id)
        if not city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City with ID {city_id} not found.",
            )
        return city

    async def update(self, city_id: int, name: str) -> City:
        city = await self.repo.update(city_id=city_id, name=name)
        if not city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City with ID {city_id} not found.",
            )
        return city

    async def remove(self, city_id: int) -> bool:
        success = await self.repo.remove(city_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City with ID {city_id} not found.",
            )
        return True

    # --- Website Scenarios ---

    async def fetch_city_by_slug(self, slug: str) -> City:
        city = await self.repo.fetch_city_by_slug(slug)
        if not city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City with slug '{slug}' not found.",
            )
        return city

    async def fetch_cities_by_state_slug(self, state_slug: str) -> List[City]:
        if not self.state_service:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="StateService dependency is not configured on CityService.",
            )

        state = await self.state_service.fetch_state_by_slug(state_slug)
        if not state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"State with slug '{state_slug}' not found.",
            )

        return await self.repo.fetch_cities_by_state_id(state.id)