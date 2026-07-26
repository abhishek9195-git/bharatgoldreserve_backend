# app/services/location_service.py
from app.repositories.location_repository import LocationRepository
from app.schemas.location_schema import StaticPathsResponse, AstroPathItem, PathParam


class LocationService:
    def __init__(self, repo: LocationRepository):
        self.repo = repo

    async def get_static_paths_data(self) -> StaticPathsResponse:
        data = await self.repo.get_all_hierarchy()

        # 1. Format Country Paths
        countries_paths = [
            AstroPathItem(params=PathParam(country=country_slug))
            for country_slug in data["countries"]
        ]

        # 2. Format State Paths
        states_paths = [
            AstroPathItem(
                params=PathParam(country=row.country_slug, state=row.slug)
            )
            for row in data["states"]
        ]

        # 3. Format City Paths
        cities_paths = [
            AstroPathItem(
                params=PathParam(
                    country=row.country_slug,
                    state=row.state_slug,
                    city=row.slug,
                )
            )
            for row in data["cities"]
        ]

        return StaticPathsResponse(
            countries=countries_paths,
            states=states_paths,
            cities=cities_paths,
        )