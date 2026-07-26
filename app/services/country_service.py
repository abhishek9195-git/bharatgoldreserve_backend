from typing import Optional
from app.db.models.country import Country
from app.repositories.country_repository import CountryRepository


class CountryService:
    def __init__(self, country_repo: CountryRepository):
        self.country_repo = country_repo

    async def fetch_slug_list(self) -> list[str]:
        return await self.country_repo.get_all_slugs()

    async def fetch_all_countries(self) -> list[Country]:
        return await self.country_repo.get_all_countries()

    async def fetch_country_by_slug(self, slug: str) -> Optional[Country]:
        return await self.country_repo.get_by_slug(slug)