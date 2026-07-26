from typing import List
from fastapi import APIRouter, Depends, status

from app.dependencies import get_state_service
from app.schemas.state_schema import StateCreate, StateResponse, StateUpdate
from app.services.state_service import StateService

router = APIRouter(prefix="/states", tags=["States"])


# --- CRUD Endpoints ---

@router.get("", response_model=List[StateResponse])
async def get_all(
    service: StateService = Depends(get_state_service),
):
    return await service.get_all()


@router.post("", response_model=StateResponse, status_code=status.HTTP_201_CREATED)
async def create(
    payload: StateCreate,
    service: StateService = Depends(get_state_service),
):
    return await service.create(
        name=payload.name, country_id=payload.country_id, slug=payload.slug
    )


@router.get("/{state_id}", response_model=StateResponse)
async def get_by_id(
    state_id: int,
    service: StateService = Depends(get_state_service),
):
    return await service.get_by_id(state_id)


@router.put("/{state_id}", response_model=StateResponse)
async def update(
    state_id: int,
    payload: StateUpdate,
    service: StateService = Depends(get_state_service),
):
    return await service.update(state_id=state_id, name=payload.name, slug=payload.slug)


@router.delete("/{state_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove(
    state_id: int,
    service: StateService = Depends(get_state_service),
):
    await service.remove(state_id)


# --- Website Scenarios ---

@router.get("/slug/{slug}", response_model=StateResponse)
async def get_state_by_slug(
    slug: str,
    service: StateService = Depends(get_state_service),
):
    return await service.fetch_state_by_slug(slug)


@router.get("/country/{country_slug}", response_model=List[StateResponse])
async def get_states_by_country_slug(
    country_slug: str,
    service: StateService = Depends(get_state_service),
):
    return await service.get_states_by_country_slug(country_slug)