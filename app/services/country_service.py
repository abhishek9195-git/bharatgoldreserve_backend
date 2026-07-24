from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.country_repository import CountryRepository

class CountryService:
    def __init__(self, repo: CountryRepository, db: AsyncSession):
        self.repo = repo
        self.db = db

    async def get_all(self):
        return await self.repo.get_all(self.db)
    
    async def create(self, name: str):
        return await self.repo.create(name, self.db)

    async def get_by_id(self, country_id: int):
        return await self.repo.get_by_id(country_id, self.db)

    async def update(self, country_id: int, name: str):
        return await self.repo.update(country_id, name, self.db)

    async def remove(self, country_id: int):
        return await self.repo.remove(country_id, self.db)

    async def fetch_country_by_slug(self, slug: str):
        return await self.repo.fetch_country_by_slug(slug, self.db)
