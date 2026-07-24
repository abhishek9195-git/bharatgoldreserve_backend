import asyncio
import json
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import async_session
from app.db.models import Country, State, City, GoldPrice
from datetime import datetime
import os, json

BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # project root
DATA_DIR = os.path.join(BASE_DIR, "data")

def load_json(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r") as f:
        return json.load(f)

sample_countries = load_json("sample_countries.json")
sample_states = load_json("sample_states.json")
sample_cities = load_json("sample_cities.json")
sample_gold_prices = load_json("sample_gold.json")

async def populate_data():
    async with async_session() as db:
        slug_to_country = {}
        slug_to_state = {}
        slug_to_city = {}

        # --- Countries ---
        for c in sample_countries:
            country = Country(name=c["name"], slug=c["slug"])
            db.add(country)
            await db.commit()
            await db.refresh(country)
            slug_to_country[c["slug"]] = country

        # --- States ---
        for s in sample_states:
            country = slug_to_country[s["country_slug"]]
            state = State(name=s["name"], slug=s["slug"], country_id=country.id)
            db.add(state)
            await db.commit()
            await db.refresh(state)
            slug_to_state[s["slug"]] = state

        # --- Cities ---
        for ci in sample_cities:
            state = slug_to_state[ci["state_slug"]]
            country = slug_to_country[ci["country_slug"]]
            city = City(name=ci["name"], slug=ci["slug"],
                        state_id=state.id, country_id=country.id)
            db.add(city)
            await db.commit()
            await db.refresh(city)
            slug_to_city[ci["slug"]] = city

        # --- Gold Prices ---
        for g in sample_gold_prices:
            city = slug_to_city[g["city_slug"]]
            gold = GoldPrice(
                carat=g["carat"],
                price=g["price"],
                unit=g["unit"],
                city_id=city.id,
                state_id=city.state_id,
                country_id=city.country_id,
                # ✅ Insert date field from JSON
                date=datetime.fromisoformat(g["date"].replace("Z", "+00:00"))
            )
            db.add(gold)
            await db.commit()

        print("✅ Sample data populated successfully!")

if __name__ == "__main__":
    asyncio.run(populate_data())
