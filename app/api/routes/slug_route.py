from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dependencies import get_city_service
from app.services.city_service import CityService
from sqlalchemy.future import select
from app.db.models import Country, State, City

router = APIRouter()

@router.get("")
async def get_all_slugs(db: AsyncSession = Depends(get_db)):
    # Query countries, states, cities
    countries = await db.execute(select(Country.slug))
    states = await db.execute(select(State.slug))
    cities = await db.execute(select(City.slug))

    slugs = [c[0] for c in countries] + [s[0] for s in states] + [ci[0] for ci in cities]
    return {"slugs": slugs}
