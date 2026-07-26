from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.db.models import State, Country


class StateRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # --- CRUD Operations ---

    async def get_all(self) -> List[State]:
        result = await self.db.execute(select(State))
        return list(result.scalars().all())

    async def create(self, name: str, country_id: int, slug: Optional[str] = None) -> State:
        generated_slug = slug or name.lower().strip().replace(" ", "-")
        state = State(
            name=name,
            slug=generated_slug,
            country_id=country_id,
        )
        self.db.add(state)
        await self.db.commit()
        await self.db.refresh(state)
        return state

    async def get_by_id(self, state_id: int) -> Optional[State]:
        result = await self.db.execute(select(State).where(State.id == state_id))
        return result.scalar_one_or_none()

    async def update(self, state_id: int, name: str, slug: Optional[str] = None) -> Optional[State]:
        state = await self.get_by_id(state_id)
        if state:
            state.name = name
            state.slug = slug or name.lower().strip().replace(" ", "-")
            await self.db.commit()
            await self.db.refresh(state)
        return state

    async def remove(self, state_id: int) -> bool:
        state = await self.get_by_id(state_id)
        if state:
            await self.db.delete(state)
            await self.db.commit()
            return True
        return False

    # --- Website Scenarios ---

    async def get_states_by_country_slug(self, country_slug: str) -> List[State]:
        """Fetch all states belonging to a country identified by its slug."""
        stmt = (
            select(State)
            .join(Country, State.country_id == Country.id)
            .where(Country.slug == country_slug)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def fetch_state_by_slug(self, slug: str) -> Optional[State]:
        result = await self.db.execute(select(State).where(State.slug == slug))
        return result.scalar_one_or_none()

    async def fetch_states_by_country_id(self, country_id: int) -> List[State]:
        result = await self.db.execute(
            select(State).where(State.country_id == country_id)
        )
        return list(result.scalars().all())