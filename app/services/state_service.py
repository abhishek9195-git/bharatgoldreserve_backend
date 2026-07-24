from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.state_repository import StateRepository
from app.services.country_service import CountryService

class StateService:
    def __init__(self, repo: StateRepository, db: AsyncSession, country_service: CountryService):
        self.repo = repo
        self.db = db
        self.country_service = country_service

    async def get_all(self):
        return await self.repo.get_all(self.db)

    async def create(self, name: str, country_id: int):
        return await self.repo.create(name, country_id, self.db)

    async def get_by_id(self, state_id: int):
        return await self.repo.get_by_id(state_id, self.db)

    async def update(self, state_id: int, name: str):
        return await self.repo.update(state_id, name, self.db)

    async def remove(self, state_id: int):
        return await self.repo.remove(state_id, self.db)

    async def fetch_state_by_slug(self, slug: str):
        return await self.repo.fetch_state_by_slug(slug, self.db)

    async def fetch_states_by_country_slug(self, country_slug: str):
        country = await self.country_service.fetch_country_by_slug(country_slug)
        if not country:
            return {"error": "Country not found"}
        return await self.repo.fetch_states(country.id, self.db)
