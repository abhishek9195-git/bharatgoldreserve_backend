from typing import List, Optional
from fastapi import HTTPException, status

from app.db.models.gold_price import GoldPrice
from app.repositories.gold_repository import GoldRepository
from app.schemas.gold_schema import GoldPriceCreate, GoldPriceUpdate
from app.services.city_service import CityService
from app.services.country_service import CountryService
from app.services.state_service import StateService


class GoldService:
    def __init__(
        self,
        repo: GoldRepository,
        city_service: CityService,
        state_service: StateService,
        country_service: CountryService,
    ):
        self.repo = repo
        self.city_service = city_service
        self.state_service = state_service
        self.country_service = country_service

    # --- Basic CRUD ---

    async def get_all(self) -> List[GoldPrice]:
        return await self.repo.get_all()

    async def create(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        city_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
    ) -> GoldPrice:
        return await self.repo.create(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            city_id=city_id,
            carat_14k=carat_14k,
            unit=unit,
        )

    async def get_by_id(self, gold_id: int) -> Optional[GoldPrice]:
        return await self.repo.get_by_id(gold_id)

    async def update(
        self,
        gold_id: int,
        carat_24k: Optional[float] = None,
        carat_22k: Optional[float] = None,
        carat_18k: Optional[float] = None,
        carat_14k: Optional[float] = None,
    ) -> Optional[GoldPrice]:
        return await self.repo.update(
            gold_id=gold_id,
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            carat_14k=carat_14k,
        )

    async def remove(self, gold_id: int) -> bool:
        return await self.repo.remove(gold_id)

    # --- Regional Lookups by Slug ---

    async def fetch_by_city_slug(self, city_slug: str) -> List[GoldPrice]:
        city = await self.city_service.fetch_city_by_slug(city_slug)
        if not city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City with slug '{city_slug}' not found."
            )
        return await self.repo.fetch_gold_by_city(city.id)

    async def fetch_by_state_slug(self, state_slug: str) -> List[GoldPrice]:
        state = await self.state_service.fetch_state_by_slug(state_slug)
        if not state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"State with slug '{state_slug}' not found."
            )
        return await self.repo.fetch_gold_by_state(state.id)

    async def fetch_by_country_slug(self, country_slug: str) -> List[GoldPrice]:
        country = await self.country_service.fetch_country_by_slug(country_slug)
        if not country:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Country with slug '{country_slug}' not found."
            )
        return await self.repo.fetch_gold_by_country(country.id)

    # --- Regional Creation Handlers ---

    async def create_gold_price_for_city(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        city_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
    ) -> GoldPrice:
        city = await self.city_service.get_by_id(city_id)
        if not city:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"City with ID {city_id} not found."
            )
        return await self.repo.create_for_city(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            city_id=city.id,
            state_id=city.state_id,
            country_id=city.country_id,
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
    ) -> GoldPrice:
        state = await self.state_service.get_by_id(state_id)
        if not state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"State with ID {state_id} not found."
            )
        return await self.repo.create_for_state(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            state_id=state.id,
            country_id=state.country_id,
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
    ) -> GoldPrice:
        country = await self.country_service.get_by_id(country_id)
        if not country:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Country with ID {country_id} not found."
            )
        return await self.repo.create_for_country(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            country_id=country.id,
            carat_14k=carat_14k,
            unit=unit,
        )

    # --- Data & History Queries ---

    async def get_gold_prices_by_slug(self, slug: str) -> List[GoldPrice]:
        clean_slug = slug.strip().lower()
        prices = await self.repo.get_gold_by_slug(clean_slug)
        if not prices:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No gold prices found for location '{clean_slug}'."
            )
        return prices

    async def get_slug_history(self, slug: str, days: int = 7) -> List[GoldPrice]:
        clean_slug = slug.strip().lower()
        data = await self.repo.get_slug_history(clean_slug, days=days)
        if not data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No historical gold prices found for location '{clean_slug}'."
            )
        return data

    async def get_price_latest(self, slug: str) -> Optional[GoldPrice]:
        clean_slug = slug.strip().lower()
        data = await self.repo.get_gold_price_latest(clean_slug)
        if not data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No recent gold price found for location '{clean_slug}'."
            )
        return data

    async def get_gold_price_history_by_slug_carat_and_number_of_days(
        self, slug: str, carat: str, days: int
    ):
        clean_slug = slug.strip().lower()
        clean_carat = carat.strip().lower()
        return await self.repo.get_history_by_carat(
            slug=clean_slug, carat=clean_carat, days=days
        )