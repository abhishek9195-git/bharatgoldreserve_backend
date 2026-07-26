from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

# --- Base Schema ---

class CityBase(BaseModel):
    name: str = Field(..., example="Los Angeles")


# --- Input Schemas ---

class CityCreate(CityBase):
    state_id: int = Field(..., example=1)


class CityUpdate(BaseModel):
    name: str = Field(..., example="Los Angeles")


# --- Output / Response Schemas ---

class CityResponse(CityBase):
    id: int
    slug: str = Field(..., example="los-angeles")
    state_id: int
    country_id: int
    last_updated: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# --- Optional Light Composite Schemas ---

class CitySummary(BaseModel):
    """Minimal representation useful for search results, lists, or gold price cards."""
    id: int
    name: str
    slug: str

    model_config = ConfigDict(from_attributes=True)


class CityWithState(CityResponse):
    """Optional response schema when state name needs to be bundled."""
    state_name: Optional[str] = None
    state_slug: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)