from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class CountryResponse(BaseModel):
    id: int
    name: str
    slug: str
    last_updated: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class SlugListResponse(BaseModel):
    slugs: list[str]