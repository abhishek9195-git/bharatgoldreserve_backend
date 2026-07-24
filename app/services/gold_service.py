from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.gold_repository import GoldRepository
from app.services.city_service import CityService
from app.services.state_service import StateService
from app.services.country_service import CountryService


class GoldService:
    def __init__(
        self,
        repo: GoldRepository,
        db: AsyncSession,
        city_service: CityService,
        state_service: StateService,
        country_service: CountryService,
    ):
        self.repo = repo
        self.db = db
        self.city_service = city_service
        self.state_service = state_service
        self.country_service = country_service

    # --- Basic CRUD ---

    async def get_all(self):
        return await self.repo.get_all(self.db)

    async def create(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        city_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
    ):
        return await self.repo.create(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            city_id=city_id,
            db=self.db,
            carat_14k=carat_14k,
            unit=unit,
        )

    async def get_by_id(self, gold_id: int):
        return await self.repo.get_by_id(gold_id, self.db)

    async def update(
        self,
        gold_id: int,
        carat_24k: Optional[float] = None,
        carat_22k: Optional[float] = None,
        carat_18k: Optional[float] = None,
        carat_14k: Optional[float] = None,
    ):
        return await self.repo.update(
            gold_id=gold_id,
            db=self.db,
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            carat_14k=carat_14k,
        )

    async def remove(self, gold_id: int):
        return await self.repo.remove(gold_id, self.db)

    # --- Regional Lookups by Slug ---

    async def fetch_by_city_slug(self, city_slug: str):
        city = await self.city_service.fetch_city_by_slug(city_slug)
        if not city:
            return {"error": "City not found"}
        return await self.repo.fetch_gold_by_city(city.id, self.db)

    async def fetch_by_state_slug(self, state_slug: str):
        state = await self.state_service.fetch_state_by_slug(state_slug)
        if not state:
            return {"error": "State not found"}
        return await self.repo.fetch_gold_by_state(state.id, self.db)

    async def fetch_by_country_slug(self, country_slug: str):
        country = await self.country_service.fetch_country_by_slug(country_slug)
        if not country:
            return {"error": "Country not found"}
        return await self.repo.fetch_gold_by_country(country.id, self.db)

    # --- Regional Creation Handlers ---

    async def create_gold_price_for_city(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        city_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
    ):
        city = await self.city_service.get_by_id(city_id)
        if not city:
            return {"error": "City not found"}
        return await self.repo.create_for_city(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            city_id=city.id,
            state_id=city.state_id,
            country_id=city.country_id,
            db=self.db,
            carat_14k=carat_14k,
            unit=unit,
        )

    async def create_gold_price_for_state(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        state_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
    ):
        state = await self.state_service.get_by_id(state_id)
        if not state:
            return {"error": "State not found"}
        return await self.repo.create_for_state(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            state_id=state.id,
            country_id=state.country_id,
            db=self.db,
            carat_14k=carat_14k,
            unit=unit,
        )

    async def create_gold_price_for_country(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        country_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
    ):
        country = await self.country_service.get_by_id(country_id)
        if not country:
            return {"error": "Country not found"}
        return await self.repo.create_for_country(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            country_id=country.id,
            db=self.db,
            carat_14k=carat_14k,
            unit=unit,
        )

    # --- Data & History Queries ---

    async def get_gold_prices_by_slug(self, slug: str):
        gold_prices = await self.repo.get_gold_by_slug(slug, self.db)
        if not gold_prices:
            return {"error": "No data found"}
        return gold_prices

    async def get_price_history(self, slug: str):
        data = await self.repo.get_gold_price_history(slug, self.db)
        if not data:
            return {"error": f"No gold history found for slug '{slug}'"}
        return data


    async def get_city_history(self, slug: str, days: int = 7):
        print("==> get_city_history")
        slug = slug.strip().lower()
        data = await self.repo.get_city_history(slug, days, self.db)
        if not data:
            return {"error": f"No gold history found for slug '{slug}'"}
        return data
    
    async def get_gold_price_history_by_slug_carat_and_number_of_days(
        self, slug: str, carat: str, days: int
    ):
        return await self.repo.get_gold_price_history_by_slug_carat_and_number_of_days(
            slug, carat, days, self.db
        )

    async def get_price_latest(self, slug: str):
        data = await self.repo.get_gold_price_latest(slug, self.db)
        if not data:
            return {"error": f"No recent price found for slug '{slug}'"}
        return data