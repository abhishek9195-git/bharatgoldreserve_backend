from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models import City, State
from sqlalchemy.orm import selectinload 

class CityRepository:
    # --- CRUD ---
    async def get_all(self, db: AsyncSession):
        result = await db.execute(
            select(City).options(selectinload(City.gold_prices))
        )
        return result.scalars().all()

    async def create(self, name: str, state_id: int, db: AsyncSession):
        # Find the state to get its country_id
        result = await db.execute(select(State).where(State.id == state_id))
        state = result.scalar_one_or_none()
        if not state:
            return {"error": "State not found"}

        city = City(
            name=name,
            slug=name.lower().replace(" ", "-"),
            state_id=state.id,
            country_id=state.country_id   # ✅ auto-populated
        )
        db.add(city)
        await db.commit()
        await db.refresh(city)
        return city

    async def get_by_id(self, city_id: int, db: AsyncSession):
        result = await db.execute(select(City).where(City.id == city_id).options(selectinload(City.gold_prices)))
        return result.scalar_one_or_none()

    async def update(self, city_id: int, name: str, db: AsyncSession):
        result = await db.execute(select(City).where(City.id == city_id))
        city = result.scalar_one_or_none()
        if city:
            city.name = name
            city.slug = name.lower().replace(" ", "-")
            await db.commit()
            await db.refresh(city)
        return city

    async def remove(self, city_id: int, db: AsyncSession):
        result = await db.execute(select(City).where(City.id == city_id))
        city = result.scalar_one_or_none()
        if city:
            await db.delete(city)
            await db.commit()
        return city

    # --- Website Scenarios ---
    async def fetch_city_by_slug(self, slug: str, db: AsyncSession):
        result = await db.execute(select(City).where(City.slug == slug).options(selectinload(City.gold_prices)))
        return result.scalar_one_or_none()

    async def fetch_cities_by_state_id(self, state_id: int, db: AsyncSession):
        result = await db.execute(select(City).where(City.state_id == state_id))
        return result.scalars().all()
