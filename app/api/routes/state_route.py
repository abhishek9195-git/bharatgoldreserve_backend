from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dependencies import get_state_service
from app.services.state_service import StateService

router = APIRouter()

# --- CRUD Endpoints ---

@router.get("/states")
async def get_all(
    service: StateService = Depends(get_state_service)
):
    return await service.get_all()

@router.post("/states")
async def create(
    name: str,
    country_id: int,
    service: StateService = Depends(get_state_service)
):
    return await service.create(name, country_id)


@router.get("/states/{state_id}")
async def get_by_id(
    state_id: int,
    service: StateService = Depends(get_state_service)
):
    return await service.get_by_id(state_id)


@router.put("/states/{state_id}")
async def update(
    state_id: int,
    name: str,
    service: StateService = Depends(get_state_service)
):
    return await service.update(state_id, name)


@router.delete("/states/{state_id}")
async def remove(
    state_id: int,
    db: AsyncSession = Depends(get_db),
    service: StateService = Depends(get_state_service)
):
    return await service.remove(state_id, db)


# --- Website Scenario ---
@router.get("/states/slug/{slug}")
async def get_state_by_slug(
    slug: str,
    service: StateService = Depends(get_state_service)
):
    return await service.fetch_state_by_slug(slug)


# --- Cascade: States by country slug ---
@router.get("/states/country/{country_slug}")
async def get_states_by_country_slug(
    country_slug: str,
    service: StateService = Depends(get_state_service)
):
    return await service.fetch_states_by_country_slug(country_slug)
