from typing import List
from fastapi import HTTPException, status

from app.db.models.state import State
from app.repositories.state_repository import StateRepository


class StateService:
    def __init__(self, state_repo: StateRepository):
        self.state_repo = state_repo

    # --- CRUD Operations ---

    async def get_all(self) -> List[State]:
        return await self.state_repo.get_all()

    async def create(
        self, name: str, country_id: int, slug: str | None = None
    ) -> State:
        return await self.state_repo.create(
            name=name, country_id=country_id, slug=slug
        )

    async def get_by_id(self, state_id: int) -> State:
        state = await self.state_repo.get_by_id(state_id)
        if not state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"State with ID {state_id} not found.",
            )
        return state

    async def update(
        self, state_id: int, name: str, slug: str | None = None
    ) -> State:
        # Verify existence before update
        await self.get_by_id(state_id)
        updated_state = await self.state_repo.update(
            state_id=state_id, name=name, slug=slug
        )
        if not updated_state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"State with ID {state_id} could not be updated.",
            )
        return updated_state

    async def remove(self, state_id: int) -> None:
        # Verify existence before removal
        await self.get_by_id(state_id)
        await self.state_repo.remove(state_id)

    # --- Website Scenarios ---

    async def get_states_by_country_slug(self, slug: str) -> State:
            state = await self.state_repo.get_states_by_country_slug(slug)
            if not state:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"State with slug '{slug}' not found.",
                )
            return state

    async def fetch_state_by_slug(self, slug: str) -> State:
        state = await self.state_repo.fetch_state_by_slug(slug)
        if not state:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"State with slug '{slug}' not found.",
            )
        return state

    async def fetch_states_by_country_id(self, country_id: int) -> List[State]:
        return await self.state_repo.fetch_states_by_country_id(country_id)