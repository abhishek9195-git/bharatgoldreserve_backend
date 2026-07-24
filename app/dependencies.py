from app.repositories.gold_repository import GoldRepository
from app.services.gold_service import GoldService
from app.repositories.city_repository import CityRepository
from app.services.city_service import CityService
from app.repositories.state_repository import StateRepository
from app.services.state_service import StateService
from app.repositories.country_repository import CountryRepository
from app.services.country_service import CountryService
from fastapi import Depends
from app.db.session import get_db

def get_country_service(db=Depends(get_db)) -> CountryService:
    repo = CountryRepository()
    return CountryService(repo, db)

def get_state_service(
    db=Depends(get_db),
    country_service: CountryService = Depends(get_country_service)
) -> StateService:
    repo = StateRepository()
    return StateService(repo, db, country_service)

def get_city_service(
    db=Depends(get_db),
    state_service: StateService = Depends(get_state_service)
) -> CityService:
    repo = CityRepository()
    return CityService(repo, db, state_service)

def get_gold_service(
    db=Depends(get_db),
    city_service: CityService = Depends(get_city_service),
    state_service: StateService = Depends(get_state_service),
    country_service: CountryService = Depends(get_country_service)
) -> GoldService:
    repo = GoldRepository()
    return GoldService(repo, db, city_service, state_service, country_service)
