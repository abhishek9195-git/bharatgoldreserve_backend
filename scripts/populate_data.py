import asyncio
import os
import json
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import async_session
from app.db.models import Country, State, City, GoldPrice

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

def load_json(filename):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

async def populate_data():
    sample_countries = load_json("sample_countries.json")
    sample_states = load_json("sample_states.json")
    sample_cities = load_json("sample_cities_720.json")
    sample_gold_prices = load_json("sample_gold_all_cities.json")

    async with async_session() as db:
        slug_to_country = {}
        slug_to_state = {}
        slug_to_city = {}

        # 1. --- Countries (Get or Create) ---
        for c in sample_countries:
            result = await db.execute(select(Country).filter_by(slug=c["slug"]))
            country = result.scalars().first()

            if not country:
                country = Country(name=c["name"], slug=c["slug"])
                db.add(country)
                await db.flush() # Assigns ID to new country object

            slug_to_country[c["slug"]] = country

        # 2. --- States (Get or Create) ---
        for s in sample_states:
            country = slug_to_country.get(s["country_slug"])
            if not country:
                print(f"⚠️ Country slug '{s['country_slug']}' not found. Skipping state '{s['name']}'.")
                continue

            result = await db.execute(select(State).filter_by(slug=s["slug"], country_id=country.id))
            state = result.scalars().first()

            if not state:
                state = State(name=s["name"], slug=s["slug"], country_id=country.id)
                db.add(state)
                await db.flush()

            slug_to_state[s["slug"]] = state

        # 3. --- Cities (Get or Create) ---
        for ci in sample_cities:
            state = slug_to_state.get(ci["state_slug"])
            country = slug_to_country.get(ci["country_slug"])

            if not state or not country:
                print(f"⚠️ Mapping missing for city '{ci['name']}'. Skipping.")
                continue

            result = await db.execute(select(City).filter_by(slug=ci["slug"], state_id=state.id))
            city = result.scalars().first()

            if not city:
                city = City(
                    name=ci["name"],
                    slug=ci["slug"],
                    state_id=state.id,
                    country_id=country.id
                )
                db.add(city)
                await db.flush()

            slug_to_city[ci["slug"]] = city

        # 4. --- Gold Prices ---
        gold_to_add = []
        for g in sample_gold_prices:
            city = slug_to_city.get(g["city_slug"])
            if not city:
                print(f"⚠️ City slug '{g['city_slug']}' not found for gold price entry. Skipping.")
                continue

            carat_clean = g["carat"].upper()
            date_obj = datetime.fromisoformat(g["date"].replace("Z", "+00:00"))

            # Optional check to avoid duplicate price entries on the same date/carat/city
            result = await db.execute(
                select(GoldPrice).filter_by(
                    city_id=city.id,
                    carat=carat_clean,
                    date=date_obj
                )
            )
            existing_price = result.scalars().first()

            if not existing_price:
                gold = GoldPrice(
                    carat=carat_clean,
                    price=g["price"],
                    unit=g["unit"],
                    city_id=city.id,
                    state_id=city.state_id,
                    country_id=city.country_id,
                    date=date_obj
                )
                gold_to_add.append(gold)

        if gold_to_add:
            db.add_all(gold_to_add)

        await db.commit()
        print("✅ Sample data populated successfully without duplicates!")

if __name__ == "__main__":
    asyncio.run(populate_data())