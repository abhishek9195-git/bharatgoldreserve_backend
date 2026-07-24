from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.city_repository import CityRepository
from app.services.state_service import StateService

class CityService:
    def __init__(self, repo: CityRepository, db: AsyncSession, state_service: StateService):
        self.repo = repo
        self.db = db
        self.state_service = state_service

    # --- CRUD ---
    async def get_all(self):
        return await self.repo.get_all(self.db)
    
    async def create(self, name: str, state_id: int,):
        return await self.repo.create(name, state_id, self.db)

    async def get_by_id(self, city_id: int):
        return await self.repo.get_by_id(city_id, self.db)

    async def update(self, city_id: int, name: str):
        return await self.repo.update(city_id, name, self.db)

    async def remove(self, city_id: int,):
        return await self.repo.remove(city_id, self.db)

    # --- Website Scenario ---
    
    async def fetch_city_by_slug(self, slug: str):
        return await self.repo.fetch_city_by_slug(slug, self.db)

    async def fetch_cities_by_state_slug(self, state_slug: str):
            # ✅ Cascade: resolve state by slug, then fetch cities
            state = await self.state_service.fetch_state_by_slug(state_slug)
            if not state:
                return {"error": "State not found"}
            return await self.repo.fetch_cities_by_state_id(state.id, self.db)
