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
        country_service: CountryService
    ):
        self.repo = repo
        self.db = db
        self.city_service = city_service
        self.state_service = state_service
        self.country_service = country_service

    async def get_all(self):
        return await self.repo.get_all(self.db)
    
    async def create(self, carat: str, price: int, unit: str, city_id: int):
        return await self.repo.create(carat, price, unit, city_id, self.db)

    async def get_by_id(self, gold_id: int):
        return await self.repo.get_by_id(gold_id, self.db)

    async def update(self, gold_id: int, price: int):
        return await self.repo.update(gold_id, price, self.db)

    async def remove(self, gold_id: int):
        return await self.repo.remove(gold_id, self.db)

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

    async def fetch_by_city_and_carat(self, city_slug: str, carat: str):
        city = await self.city_service.fetch_city_by_slug(city_slug)
        if not city:
            return {"error": "City not found"}
        return await self.repo.fetch_gold_by_city_and_carat(city.id, carat, self.db)
    
    async def createGoldPriceForCity(self, carat: str, price: int, unit: str, city_id: int):
        city = await self.city_service.get_by_id(city_id)
        if not city:
            return {"error": "City not found"}
        return await self.repo.create_for_city(carat, price, unit, city.id, city.state_id, city.country_id, self.db)

    async def createGoldPriceForState(self, carat: str, price: int, unit: str, state_id: int):
        state = await self.state_service.get_by_id(state_id)
        if not state:
            return {"error": "State not found"}
        return await self.repo.create_for_state(carat, price, unit, state.id, state.country_id, self.db)

    async def createGoldPriceForCountry(self, carat: str, price: int, unit: str, country_id: int):
        country = await self.country_service.get_by_id(country_id)
        if not country:
            return {"error": "Country not found"}
        return await self.repo.create_for_country(carat, price, unit, country.id, self.db)
    

    async def get_gold_prices_by_slug(self, slug: str):
        gold_prices = await self.repo.get_gold_by_slug(slug, self.db)
        if not gold_prices:
            return {"error": "No data found"}
        return gold_prices

    async def get_metal_prices_by_slug(self, slug: str):
        data = await self.repo.get_metal_prices_by_slug(slug, self.db)
        if not data:
            return {"error": "No data found"}
        return data
    
    async def get_price_history(self, slug: str):
        data = await self.repo.get_gold_price_history(slug, self.db)
        if not data:
            return {"error": f"No gold history found for slug '{slug}'"}
        return data
    
    async def get_gold_price_history_by_slug_carat_and_number_of_days(self, slug: str, carat: str, days: int):
        return await self.repo.get_gold_price_history_by_slug_carat_and_number_of_days(
            slug, carat, days, self.db
        )
    
    async def get_price_latest(self, slug: str):
        return await self.repo.get_gold_price_latest(slug, self.db)