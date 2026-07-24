from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel, Field
from app.dependencies import get_gold_service
from app.services.gold_service import GoldService

router = APIRouter(prefix="/gold", tags=["Gold Prices"])

# --- Pydantic Schemas for Request Payload Validation ---

class GoldPriceCreate(BaseModel):
    carat_24k: float = Field(..., gt=0, description="24K gold price")
    carat_22k: float = Field(..., gt=0, description="22K gold price")
    carat_18k: float = Field(..., gt=0, description="18K gold price")
    carat_14k: Optional[float] = Field(None, gt=0, description="14K gold price (optional)")
    unit: str = Field("per gram", example="per gram")
    city_id: int = Field(..., description="Target city ID")


class GoldPriceCreateLocation(BaseModel):
    carat_24k: float = Field(..., gt=0)
    carat_22k: float = Field(..., gt=0)
    carat_18k: float = Field(..., gt=0)
    carat_14k: Optional[float] = Field(None, gt=0)
    unit: str = Field("per gram")


class GoldPriceUpdate(BaseModel):
    carat_24k: Optional[float] = Field(None, gt=0)
    carat_22k: Optional[float] = Field(None, gt=0)
    carat_18k: Optional[float] = Field(None, gt=0)
    carat_14k: Optional[float] = Field(None, gt=0)


# --- Basic CRUD Endpoints ---

@router.get("", summary="Get all gold price entries")
async def get_all(
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_all()


@router.post("", status_code=status.HTTP_201_CREATED, summary="Create a gold price record for a city")
async def create(
    payload: GoldPriceCreate,
    service: GoldService = Depends(get_gold_service)
):
    return await service.create(
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        city_id=payload.city_id,
        carat_14k=payload.carat_14k,
        unit=payload.unit,
    )


@router.get("/id/{record_id}", summary="Get gold price record by ID")
async def get_by_id(
    record_id: int,
    service: GoldService = Depends(get_gold_service)
):
    result = await service.get_by_id(record_id)
    if not result:
        raise HTTPException(status_code=404, detail="Gold price record not found")
    return result


@router.put("/id/{price_id}", summary="Update gold price record by ID")
async def update(
    price_id: int,
    payload: GoldPriceUpdate,
    service: GoldService = Depends(get_gold_service)
):
    result = await service.update(
        gold_id=price_id,
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        carat_14k=payload.carat_14k,
    )
    if not result:
        raise HTTPException(status_code=404, detail="Gold price record not found")
    return result


@router.delete("/id/{price_id}", summary="Delete gold price record by ID")
async def remove(
    price_id: int,
    service: GoldService = Depends(get_gold_service)
):
    result = await service.remove(price_id)
    if not result:
        raise HTTPException(status_code=404, detail="Gold price record not found")
    return {"message": f"Successfully deleted record ID {price_id}"}


# --- Slug Lookup & Metal Summary Routes ---

@router.get("/slug/{slug}", summary="Get gold prices by location slug")
async def get_gold_by_slug(
    slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_gold_prices_by_slug(slug)

# --- Analytics & Historical Charting Endpoints ---

@router.get("/{slug}/latest", summary="Get the latest gold price entry for a location")
async def get_gold_latest(
    slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_price_latest(slug)


@router.get("/{slug}/historyy", summary="Get complete historical daily rates for a location")
async def get_gold_history(
    slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_price_history(slug)

@router.get("/{slug}/history")
async def get_gold_history(
    slug: str,
    days: int = Query(default=7, ge=1, le=365, description="Number of historical days to fetch"),
    service: GoldService = Depends(get_gold_service)
):
    """
    Fetches historical gold price trends for a given city slug.
    """
    history = await service.get_city_history(
        slug,
        days=days
    )
    
    if not history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No historical gold prices found for city '{slug}'."
        )
        
    return history

@router.get("/history/{slug}/{carat}/{number_of_days}", summary="Get trailing historical trends for a specific carat")
async def get_gold_price_history_by_slug_carat_and_days(
    slug: str,
    carat: str,
    number_of_days: int,
    service: GoldService = Depends(get_gold_service)
):
    return await service.get_gold_price_history_by_slug_carat_and_number_of_days(
        slug=slug, carat=carat, days=number_of_days
    )


# --- Regional Location Lookups ---

@router.get("/city/{city_slug}", summary="Fetch all records by City slug")
async def get_gold_by_city_slug(
    city_slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.fetch_by_city_slug(city_slug)


@router.get("/state/{state_slug}", summary="Fetch all records by State slug")
async def gold_price_by_state(
    state_slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.fetch_by_state_slug(state_slug)


@router.get("/country/{country_slug}", summary="Fetch all records by Country slug")
async def gold_price_by_country(
    country_slug: str,
    service: GoldService = Depends(get_gold_service)
):
    return await service.fetch_by_country_slug(country_slug)


# --- Location-Specific Creation Handlers ---

@router.post("/city/{city_id}", status_code=status.HTTP_201_CREATED, summary="Create entry for specific city")
async def create_gold_for_city(
    city_id: int,
    payload: GoldPriceCreateLocation,
    service: GoldService = Depends(get_gold_service)
):
    return await service.create_gold_price_for_city(
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        city_id=city_id,
        carat_14k=payload.carat_14k,
        unit=payload.unit,
    )


@router.post("/state/{state_id}", status_code=status.HTTP_201_CREATED, summary="Create entry for specific state")
async def create_gold_for_state(
    state_id: int,
    payload: GoldPriceCreateLocation,
    service: GoldService = Depends(get_gold_service)
):
    return await service.create_gold_price_for_state(
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        state_id=state_id,
        carat_14k=payload.carat_14k,
        unit=payload.unit,
    )


@router.post("/country/{country_id}", status_code=status.HTTP_201_CREATED, summary="Create entry for specific country")
async def create_gold_for_country(
    country_id: int,
    payload: GoldPriceCreateLocation,
    service: GoldService = Depends(get_gold_service)
):
    return await service.create_gold_price_for_country(
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        country_id=country_id,
        carat_14k=payload.carat_14k,
        unit=payload.unit,
    )