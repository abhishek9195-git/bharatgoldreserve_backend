# app/repositories/country_repository.py

from sqlalchemy import select, union_all
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.country import Country
from app.db.models.state import State
from app.db.models.city import City
from typing import Optional

class CountryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_slugs(self) -> list[str]:
        """Fetches all country, state, and city slugs in a single query."""
        q_countries = select(Country.slug)
        q_states = select(State.slug)
        q_cities = select(City.slug)

        stmt = union_all(q_countries, q_states, q_cities)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_all_countries(self) -> list[Country]:
        stmt = select(Country)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_slug(self, slug: str) -> Optional[Country]:
        stmt = select(Country).where(Country.slug == slug)
        result = await self.session.execute(stmt)
        return result.scalars().first()