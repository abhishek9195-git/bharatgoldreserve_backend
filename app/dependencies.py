from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

# Repositories
from app.repositories.city_repository import CityRepository
from app.repositories.country_repository import CountryRepository
from app.repositories.gold_repository import GoldRepository
from app.repositories.state_repository import StateRepository
from app.repositories.location_repository import LocationRepository

# Services
from app.services.city_service import CityService
from app.services.country_service import CountryService
from app.services.gold_service import GoldService
from app.services.state_service import StateService
from app.services.location_service import LocationService

# --- Repository Dependencies ---

def get_country_repository(db: AsyncSession = Depends(get_db)) -> CountryRepository:
    return CountryRepository(session=db)


async def get_state_repository(db: AsyncSession = Depends(get_db)) -> StateRepository:
    return StateRepository(db=db)  # Changed 'session=db' to 'db=db'

def get_city_repository(db: AsyncSession = Depends(get_db)) -> CityRepository:
    return CityRepository(session=db)


def get_gold_repository(db: AsyncSession = Depends(get_db)) -> GoldRepository:
    return GoldRepository(session=db)


# --- Service Dependencies ---

async def get_country_service(
    repo: CountryRepository = Depends(get_country_repository),
) -> CountryService:
    return CountryService(country_repo=repo)


async def get_state_service(
    repo: StateRepository = Depends(get_state_repository),
) -> StateService:
    return StateService(state_repo=repo)


async def get_city_service(
    city_repo: CityRepository = Depends(get_city_repository),
    state_service: StateService = Depends(get_state_service),
) -> CityService:
    return CityService(repo=city_repo, state_service=state_service)


def get_gold_service(
    repo: GoldRepository = Depends(get_gold_repository),
    city_service: CityService = Depends(get_city_service),
    state_service: StateService = Depends(get_state_service),
    country_service: CountryService = Depends(get_country_service),
) -> GoldService:
    return GoldService(
        repo=repo,
        city_service=city_service,
        state_service=state_service,
        country_service=country_service,
    )

async def get_location_repository(
    db: AsyncSession = Depends(get_db),
) -> LocationRepository:
    return LocationRepository(db=db)


async def get_location_service(
    repo: LocationRepository = Depends(get_location_repository),
) -> LocationService:
    return LocationService(repo=repo)