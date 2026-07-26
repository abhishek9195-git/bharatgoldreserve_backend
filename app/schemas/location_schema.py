# app/schemas/location_schema.py
from typing import List, Optional
from pydantic import BaseModel


class PathParam(BaseModel):
    country: str
    state: Optional[str] = None
    city: Optional[str] = None


class AstroPathItem(BaseModel):
    params: PathParam


class StaticPathsResponse(BaseModel):
    countries: List[AstroPathItem]
    states: List[AstroPathItem]
    cities: List[AstroPathItem]