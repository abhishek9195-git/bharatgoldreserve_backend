# app/api/routes/location_route.py
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.session import get_db
from app.db.models.location import Country, State, City
from sqlalchemy.orm import selectinload

router = APIRouter()

@router.get("/countries")
async def get_countries(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Country))
    return result.scalars().all()

@router.get("/states/{country_id}")
async def get_states(country_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(State).where(State.country_id == country_id))
    return result.scalars().all()

@router.get("/cities/{state_id}")
async def get_cities(state_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(City)
        .options(selectinload(City.gold_prices))   # ✅ eager load gold prices
        .where(City.state_id == state_id)
    )
    cities = result.scalars().all()
    return cities
