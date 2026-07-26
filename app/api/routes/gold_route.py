from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Path, Query, status

from app.dependencies import get_gold_service
from app.schemas.gold_schema import GoldPriceCreate, GoldPriceCreateLocation, GoldPriceResponse, GoldPriceUpdate

from app.services.gold_service import GoldService

router = APIRouter(prefix="/gold", tags=["Gold Prices"])


# --- Basic CRUD Endpoints ---

@router.get(
    "",
    response_model=List[GoldPriceResponse],
    summary="Get all gold price entries"
)
async def get_all(
    service: GoldService = Depends(get_gold_service)
):
    """Fetches all gold price entries across all locations."""
    return await service.get_all()


@router.post(
    "",
    response_model=GoldPriceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a gold price record for a city"
)
async def create(
    payload: GoldPriceCreate,
    service: GoldService = Depends(get_gold_service)
):
    """Creates a new gold price entry for a specified city."""
    return await service.create(
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        city_id=payload.city_id,
        carat_14k=payload.carat_14k,
        unit=payload.unit,
    )


@router.get(
    "/id/{record_id}",
    response_model=GoldPriceResponse,
    summary="Get gold price record by ID"
)
async def get_by_id(
    record_id: int = Path(..., description="Unique database ID of the gold price record"),
    service: GoldService = Depends(get_gold_service)
):
    """Retrieves a single gold price record by its primary key ID."""
    result = await service.get_by_id(record_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gold price record with ID {record_id} not found."
        )
    return result


@router.put(
    "/id/{price_id}",
    response_model=GoldPriceResponse,
    summary="Update gold price record by ID"
)
async def update(
    price_id: int = Path(..., description="Unique database ID to update"),
    payload: GoldPriceUpdate = ...,
    service: GoldService = Depends(get_gold_service)
):
    """Updates selected carat rates for an existing gold price record."""
    result = await service.update(
        gold_id=price_id,
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        carat_14k=payload.carat_14k,
    )
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gold price record with ID {price_id} not found."
        )
    return result


@router.delete(
    "/id/{price_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete gold price record by ID"
)
async def remove(
    price_id: int = Path(..., description="Unique database ID to delete"),
    service: GoldService = Depends(get_gold_service)
):
    """Deletes a gold price record by its ID."""
    result = await service.remove(price_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gold price record with ID {price_id} not found."
        )
    return {"message": f"Successfully deleted gold price record ID {price_id}"}


# --- Slug Lookup & Metal Summary Routes ---

@router.get(
    "/slug/{slug}",
    response_model=List[GoldPriceResponse],
    summary="Get gold prices by location slug"
)
async def get_gold_by_slug(
    slug: str = Path(..., description="Location slug (e.g., 'mumbai', 'maharashtra', 'india')"),
    service: GoldService = Depends(get_gold_service)
):
    """Fetches all gold price entries for a given location slug."""
    prices = await service.get_gold_prices_by_slug(slug)
    if not prices:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No gold price records found for location slug '{slug}'."
        )
    return prices


# --- Regional Location Lookups ---

@router.get(
    "/city/{city_slug}",
    response_model=List[GoldPriceResponse],
    summary="Fetch all records by City slug"
)
async def get_gold_by_city_slug(
    city_slug: str = Path(..., description="City slug"),
    service: GoldService = Depends(get_gold_service)
):
    """Fetches gold price records specifically associated with a city slug."""
    return await service.fetch_by_city_slug(city_slug)


@router.get(
    "/state/{state_slug}",
    response_model=List[GoldPriceResponse],
    summary="Fetch all records by State slug"
)
async def gold_price_by_state(
    state_slug: str = Path(..., description="State slug"),
    service: GoldService = Depends(get_gold_service)
):
    """Fetches gold price records specifically associated with a state slug."""
    return await service.fetch_by_state_slug(state_slug)


@router.get(
    "/country/{country_slug}",
    response_model=List[GoldPriceResponse],
    summary="Fetch all records by Country slug"
)
async def gold_price_by_country(
    country_slug: str = Path(..., description="Country slug"),
    service: GoldService = Depends(get_gold_service)
):
    """Fetches gold price records specifically associated with a country slug."""
    return await service.fetch_by_country_slug(country_slug)


# --- Analytics & Historical Charting Endpoints ---

@router.get(
    "/history/{slug}/{carat}/{number_of_days}",
    summary="Get trailing historical trends for a specific carat"
)
async def get_gold_price_history_by_slug_carat_and_days(
    slug: str = Path(..., description="Location slug"),
    carat: str = Path(..., description="Carat value (e.g., '24k', '22k', '18k')"),
    number_of_days: int = Path(..., ge=1, le=365, description="Trailing number of days"),
    service: GoldService = Depends(get_gold_service)
):
    """Fetches trailing price points for a specific carat size over a defined day window."""
    return await service.get_gold_price_history_by_slug_carat_and_number_of_days(
        slug=slug, carat=carat, days=number_of_days
    )


@router.get(
    "/{slug}/latest",
    response_model=GoldPriceResponse,
    summary="Get the latest gold price entry for a location"
)
async def get_gold_latest(
    slug: str = Path(..., description="Location slug"),
    service: GoldService = Depends(get_gold_service)
):
    """Fetches the single most recent gold price entry for a location slug."""
    price = await service.get_price_latest(slug)
    if not price:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No recent gold price record found for '{slug}'."
        )
    return price


@router.get(
    "/{slug}/history",
    response_model=List[GoldPriceResponse],
    summary="Get historical gold price entries for a location"
)
async def get_gold_history(
    slug: str = Path(..., description="Location slug"),
    days: int = Query(default=7, ge=1, le=365, description="Number of historical days to fetch"),
    service: GoldService = Depends(get_gold_service)
):
    """Fetches historical gold price trends for a given location slug."""
    history = await service.get_slug_history(slug, days=days)
    if not history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No historical gold prices found for location '{slug}'."
        )
    return history


# --- Location-Specific Creation Handlers ---

@router.post(
    "/city/{city_id}",
    response_model=GoldPriceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create entry for specific city"
)
async def create_gold_for_city(
    city_id: int = Path(..., description="Target City ID"),
    payload: GoldPriceCreateLocation = ...,
    service: GoldService = Depends(get_gold_service)
):
    """Creates a gold price entry explicitly bound to a city ID."""
    return await service.create_gold_price_for_city(
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        city_id=city_id,
        carat_14k=payload.carat_14k,
        unit=payload.unit,
    )


@router.post(
    "/state/{state_id}",
    response_model=GoldPriceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create entry for specific state"
)
async def create_gold_for_state(
    state_id: int = Path(..., description="Target State ID"),
    payload: GoldPriceCreateLocation = ...,
    service: GoldService = Depends(get_gold_service)
):
    """Creates a gold price entry explicitly bound to a state ID."""
    return await service.create_gold_price_for_state(
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        state_id=state_id,
        carat_14k=payload.carat_14k,
        unit=payload.unit,
    )


@router.post(
    "/country/{country_id}",
    response_model=GoldPriceResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create entry for specific country"
)
async def create_gold_for_country(
    country_id: int = Path(..., description="Target Country ID"),
    payload: GoldPriceCreateLocation = ...,
    service: GoldService = Depends(get_gold_service)
):
    """Creates a gold price entry explicitly bound to a country ID."""
    return await service.create_gold_price_for_country(
        carat_24k=payload.carat_24k,
        carat_22k=payload.carat_22k,
        carat_18k=payload.carat_18k,
        country_id=country_id,
        carat_14k=payload.carat_14k,
        unit=payload.unit,
    )