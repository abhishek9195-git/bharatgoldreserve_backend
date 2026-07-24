# app/schemas/gold_schema.py
from pydantic import BaseModel
from datetime import date

class CreateGoldPrice(BaseModel):
    carat: str
    price: float
    unit: str
    date: date
    city_id: int

class GoldPrice(CreateGoldPrice):
    id: int
    class Config:
        orm_mode = True
