from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


# --- Base Schema ---

class StateBase(BaseModel):
    name: str = Field(..., example="California")


# --- Input / Request Schemas ---

class StateCreate(StateBase):
    country_id: int = Field(..., example=1)
    slug: Optional[str] = Field(None, example="california")


class StateUpdate(BaseModel):
    name: str = Field(..., example="California")
    slug: Optional[str] = Field(None, example="california")


# --- Response / Output Schemas ---

class StateResponse(StateBase):
    id: int
    slug: str = Field(..., example="california")
    country_id: int

    model_config = ConfigDict(from_attributes=True)


# --- Composite / Extended Schemas (Optional) ---

class StateSummary(BaseModel):
    """Lightweight representation for search dropdowns or minimal cards."""
    id: int
    name: str
    slug: str

    model_config = ConfigDict(from_attributes=True)


class StateWithCities(StateResponse):
    """Optional schema when listing cities under a state in single views."""
    cities_count: Optional[int] = 0

    model_config = ConfigDict(from_attributes=True)