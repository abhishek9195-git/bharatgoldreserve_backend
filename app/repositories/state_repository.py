from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models.state import State

class StateRepository:
    # --- CRUD ---
    async def get_all(self, db: AsyncSession):
        result = await db.execute(select(State))
        return result.scalars().all()

    async def create(self, name: str, country_id: int, db: AsyncSession):
        state = State(name=name, slug=name.lower().replace(" ", "-"), country_id=country_id)
        db.add(state)
        await db.commit()
        await db.refresh(state)
        return state

    async def get_by_id(self, state_id: int, db: AsyncSession):
        result = await db.execute(select(State).where(State.id == state_id))
        return result.scalar_one_or_none()

    async def update(self, state_id: int, name: str, db: AsyncSession):
        result = await db.execute(select(State).where(State.id == state_id))
        state = result.scalar_one_or_none()
        if state:
            state.name = name
            state.slug = name.lower().replace(" ", "-")
            await db.commit()
            await db.refresh(state)
        return state

    async def remove(self, state_id: int, db: AsyncSession):
        result = await db.execute(select(State).where(State.id == state_id))
        state = result.scalar_one_or_none()
        if state:
            await db.delete(state)
            await db.commit()
        return state

    # --- Website Scenarios ---
    async def fetch_state_by_slug(self, slug: str, db: AsyncSession):
        result = await db.execute(select(State).where(State.slug == slug))
        return result.scalar_one_or_none()

    async def fetch_states(self, country_id: int, db: AsyncSession):
        result = await db.execute(select(State).where(State.country_id == country_id))
        return result.scalars().all()
