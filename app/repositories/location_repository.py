# app/repositories/location_repository.py
from typing import List, Dict
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Country, State, City


class LocationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_hierarchy(self) -> Dict:
        """Fetch countries, states, and cities with parent relationships in bulk."""
        
        # 1. Countries
        countries_res = await self.db.execute(select(Country.slug))
        countries = [row[0] for row in countries_res.all()]

        # 2. States with Country Slugs
        states_stmt = (
            select(State.slug, Country.slug.label("country_slug"))
            .join(Country, State.country_id == Country.id)
        )
        states_res = await self.db.execute(states_stmt)
        states = states_res.all()

        # 3. Cities with State and Country Slugs
        cities_stmt = (
            select(
                City.slug,
                State.slug.label("state_slug"),
                Country.slug.label("country_slug"),
            )
            .join(State, City.state_id == State.id)
            .join(Country, State.country_id == Country.id)
        )
        cities_res = await self.db.execute(cities_stmt)
        cities = cities_res.all()

        return {
            "countries": countries,
            "states": states,
            "cities": cities,
        }