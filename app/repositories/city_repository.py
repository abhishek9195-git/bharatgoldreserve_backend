from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.city import City
from app.db.models.state import State


class CityRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- CRUD Operations ---

    async def get_all(self) -> List[City]:
        """Fetches all cities without heavy relationship preloading."""
        stmt = select(City)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(self, name: str, state_id: int) -> Optional[City]:
        """Creates a city while inheriting country_id directly from the parent state."""
        state_stmt = select(State).where(State.id == state_id)
        res = await self.session.execute(state_stmt)
        state = res.scalar_one_or_none()

        if not state:
            return None

        clean_slug = name.strip().lower().replace(" ", "-")
        city = City(
            name=name,
            slug=clean_slug,
            state_id=state.id,
            country_id=state.country_id,  # Auto-populated
        )
        self.session.add(city)
        await self.session.commit()
        await self.session.refresh(city)
        return city

    async def get_by_id(self, city_id: int) -> Optional[City]:
        stmt = select(City).where(City.id == city_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def update(self, city_id: int, name: str) -> Optional[City]:
        city = await self.get_by_id(city_id)
        if city:
            city.name = name
            city.slug = name.strip().lower().replace(" ", "-")
            await self.session.commit()
            await self.session.refresh(city)
        return city

    async def remove(self, city_id: int) -> bool:
        city = await self.get_by_id(city_id)
        if city:
            await self.session.delete(city)
            await self.session.commit()
            return True
        return False

    # --- Website Scenarios ---

    async def fetch_city_by_slug(self, slug: str) -> Optional[City]:
        clean_slug = slug.strip().lower()
        stmt = select(City).where(City.slug == clean_slug)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def fetch_cities_by_state_id(self, state_id: int) -> List[City]:
        stmt = select(City).where(City.state_id == state_id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())