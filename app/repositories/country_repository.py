from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models import Country, State, City
from sqlalchemy.orm import selectinload

class CountryRepository:
    # --- CRUD ---

    async def get_all(self, db: AsyncSession):
        result = await db.execute(
            select(Country)
            .options(
                # load country-level prices
                selectinload(Country.gold_prices),

                # load states + their prices
                selectinload(Country.states)
                .options(
                    selectinload(State.gold_prices),
                    # load cities + their prices
                    selectinload(State.cities)
                    .options(
                        selectinload(City.gold_prices)
                    )
                )
            )
        )
        return result.scalars().all()
    
    async def create(self, name: str, db: AsyncSession):
        country = Country(name=name, slug=name.lower().replace(" ", "-"))
        db.add(country)
        await db.commit()
        await db.refresh(country)
        return country

    async def get_by_id(self, country_id: int, db: AsyncSession):
        result = await db.execute(select(Country).where(Country.id == country_id))
        return result.scalar_one_or_none()

    async def update(self, country_id: int, name: str, db: AsyncSession):
        result = await db.execute(select(Country).where(Country.id == country_id))
        country = result.scalar_one_or_none()
        if country:
            country.name = name
            country.slug = name.lower().replace(" ", "-")
            await db.commit()
            await db.refresh(country)
        return country

    async def remove(self, country_id: int, db: AsyncSession):
        result = await db.execute(select(Country).where(Country.id == country_id))
        country = result.scalar_one_or_none()
        if country:
            await db.delete(country)
            await db.commit()
        return country

    # --- Website Scenarios ---
    async def fetch_all_countries(self, db: AsyncSession):
        result = await db.execute(select(Country))
        return result.scalars().all()

    async def fetch_country_by_slug(self, slug: str, db: AsyncSession):
        result = await db.execute(select(Country).where(Country.slug == slug))
        return result.scalar_one_or_none()
