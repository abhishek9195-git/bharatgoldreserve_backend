from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


# --- Shared Base Properties ---

class GoldPriceBase(BaseModel):
    carat_24k: float = Field(..., gt=0, description="24K gold price rate per unit")
    carat_22k: float = Field(..., gt=0, description="22K gold price rate per unit")
    carat_18k: float = Field(..., gt=0, description="18K gold price rate per unit")
    carat_14k: Optional[float] = Field(None, gt=0, description="14K gold price rate per unit (optional)")
    unit: str = Field(default="per gram", description="Unit of measurement (e.g., 'per gram', 'per 10g')")


# --- Request Schemas ---

class GoldPriceCreate(GoldPriceBase):
    """Payload for creating a generic or city-bound gold price entry."""
    city_id: int = Field(..., description="Target City ID")
    date: Optional[datetime] = Field(None, description="Timestamp for the price entry (defaults to UTC now)")


class GoldPriceCreateLocation(GoldPriceBase):
    """Payload for creating a gold price entry bound directly to a specific city_id, state_id, or country_id path."""
    date: Optional[datetime] = Field(None, description="Timestamp for the price entry (defaults to UTC now)")


class GoldPriceUpdate(BaseModel):
    """Payload for updating existing gold price rates."""
    carat_24k: Optional[float] = Field(None, gt=0, description="Updated 24K gold price")
    carat_22k: Optional[float] = Field(None, gt=0, description="Updated 22K gold price")
    carat_18k: Optional[float] = Field(None, gt=0, description="Updated 18K gold price")
    carat_14k: Optional[float] = Field(None, gt=0, description="Updated 14K gold price")
    unit: Optional[str] = Field(None, description="Updated unit context")


# --- Response Schema ---

class GoldPriceResponse(GoldPriceBase):
    """Flat response payload without nested model relations to maximize serialization speed."""
    id: int
    date: datetime
    country_id: Optional[int] = None
    state_id: Optional[int] = None
    city_id: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


# --- Custom Analytic/Historical Response Schemas ---

class CaratHistoryPoint(BaseModel):
    """Specific single-carat historical data point for charting endpoints."""
    date: str
    price: float
    unit: str