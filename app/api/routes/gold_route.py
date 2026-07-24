from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dependencies import get_gold_service
from app.services.gold_service import GoldService

router = APIRouter()

# --- CRUD Endpoints ---

@router.get("/gold")
async def get_all(
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_all()

@router.get("/gold/{slug}")
async def get_gold_by_slug(
    slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_gold_prices_by_slug(slug)

@router.get("/metal/{slug}")
async def get_gold_by_slug(
    slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_metal_prices_by_slug(slug)

@router.post("/gold")
async def create(
    carat: str,
    price: int,
    unit: str,
    city_id: int,
    service: GoldService = Depends(get_gold_service)
):
    return await service.create(carat, price, unit, city_id)

@router.get("/gold/id/{price_id}")
async def get_by_id(
    price_id: int,
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_by_id(price_id)

@router.put("/gold/id/{price_id}")
async def update(
    price_id: int,
    price: int,
    service: GoldService = Depends(get_gold_service)
):
    return await service.update(price_id, price)

@router.delete("/gold/id/{price_id}")
async def remove(
    price_id: int,
    service: GoldService = Depends(get_gold_service)
):
    return await service.remove(price_id)

# --- Website Scenarios ---
@router.get("/gold/{slug}/latest")
async def get_gold_latest(
    slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_price_latest(slug)

@router.get("/gold/{slug}/history")
async def get_gold_history(
    slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_price_history(slug)

@router.get("/gold/history/{city_slug}/{carat}/{number_of_days}")
async def get_gold_price_history_by_slug_carat_and_numberOfDays(city_slug: str, carat: str, number_of_days: int, service: GoldService = Depends(get_gold_service)):
    return await service.get_gold_price_history_by_slug_carat_and_number_of_days(city_slug, carat, number_of_days)

@router.get("/gold/city/{city_slug}")
async def get_gold_by_city_slug(
    city_slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.fetch_by_city_slug(city_slug)

@router.get("/gold/state/{state_slug}")
async def gold_price_by_state(
    state_slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.fetch_by_state_slug(state_slug)

@router.get("/gold/country/{country_slug}")
async def gold_price_by_country(
    country_slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.fetch_by_country_slug(country_slug)

@router.get("/gold/city/{city_slug}/carat/{carat}")
async def gold_price_by_carat(
    city_slug: str,
    carat: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.fetch_by_city_and_carat(city_slug, carat)

@router.post("/gold/city")
async def create_gold_for_city(
    carat: str,
    price: int,
    unit: str,
    city_id: int,
    service: GoldService = Depends(get_gold_service)
):
    return await service.createGoldPriceForCity(carat, price, unit, city_id)


@router.post("/gold/state")
async def create_gold_for_state(
    carat: str,
    price: int,
    unit: str,
    state_id: int,
    service: GoldService = Depends(get_gold_service)
):
    return await service.createGoldPriceForState(carat, price, unit, state_id)


@router.post("/gold/country")
async def create_gold_for_country(
    carat: str,
    price: int,
    unit: str,
    country_id: int,
    service: GoldService = Depends(get_gold_service)
):
    return await service.createGoldPriceForCountry(carat, price, unit, country_id)
