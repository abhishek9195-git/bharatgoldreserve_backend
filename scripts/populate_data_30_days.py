import asyncio
import json
import os
import random
from datetime import datetime, timedelta, timezone
from typing import Dict, List

from sqlalchemy import select
from app.db.models import City, Country, GoldPrice, State
from app.db.session import async_session

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")


def load_json(filename: str):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        print(f"⚠️ File not found: {path}")
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def parse_date(date_str: str) -> datetime:
    """Safely converts ISO or date string to a naive/aware datetime object."""
    cleaned = date_str.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(cleaned)
    except ValueError:
        return datetime.strptime(date_str, "%Y-%m-%d")


def generate_30_day_history(base_entries: List[dict], days: int = 30) -> List[dict]:
    """Generates `days` worth of historical gold data starting from the base date.
    
    Applies realistic market fluctuations (~ -0.8% to +0.8% per day) while preserving
    strict carat ratios across 24K, 22K, 18K, and 14K.
    """
    history_entries = []
    
    # Group base entries by city/location
    for entry in base_entries:
        base_date = parse_date(entry.get("date", "2026-07-24T00:00:00Z"))
        
        # Starting 24k base price
        base_24k = float(entry.get("carat_24k", 14485.0))
        
        # Use deterministic seed per city so runs are reproducible across days
        city_identifier = entry.get("city_slug") or entry.get("state_slug") or "default"
        rng = random.Random(hash(city_identifier))

        current_24k = base_24k

        for day in range(days):
            # Target date going backward from base_date
            target_date = base_date - timedelta(days=day)

            if day > 0:
                # Market fluctuation between -0.8% and +0.8% per day
                change_pct = rng.uniform(-0.008, 0.008)
                current_24k = round(current_24k * (1 + change_pct), 2)

            # Derive lower carats based on standard purity ratios if not explicitly given
            carat_22k = round(current_24k * (22 / 24), 2)
            carat_18k = round(current_24k * (18 / 24), 2)
            carat_14k = round(current_24k * (14 / 24), 2)

            history_entries.append({
                "city_slug": entry.get("city_slug"),
                "state_slug": entry.get("state_slug"),
                "country_slug": entry.get("country_slug"),
                "unit": entry.get("unit", "per gram"),
                "date": target_date.isoformat(),
                "carat_24k": current_24k,
                "carat_22k": carat_22k,
                "carat_18k": carat_18k,
                "carat_14k": carat_14k,
            })

    return history_entries


async def populate_data():
    sample_countries = load_json("sample_countries.json")
    sample_states = load_json("sample_states.json")
    sample_cities = load_json("sample_cities_720.json") or load_json("cities.json")
    sample_gold_prices = load_json("live_gold_all_cities.json") or load_json("sample_gold.json")

    async with async_session() as db:
        print("🔄 Pre-loading existing location maps from PostgreSQL...")

        # Bulk load existing database entities to prevent N+1 queries
        res_countries = await db.execute(select(Country))
        slug_to_country: Dict[str, Country] = {
            c.slug: c for c in res_countries.scalars().all()
        }

        res_states = await db.execute(select(State))
        slug_to_state: Dict[str, State] = {
            s.slug: s for s in res_states.scalars().all()
        }

        res_cities = await db.execute(select(City))
        slug_to_city: Dict[str, City] = {
            c.slug: c for c in res_cities.scalars().all()
        }

        # 1. --- Countries ---
        for c in sample_countries:
            if c["slug"] not in slug_to_country:
                country = Country(name=c["name"], slug=c["slug"])
                db.add(country)
                await db.flush()  # Populates country.id
                slug_to_country[c["slug"]] = country

        # 2. --- States ---
        for s in sample_states:
            country = slug_to_country.get(s["country_slug"])
            if not country:
                print(
                    f"⚠️ Country slug '{s['country_slug']}' not found. Skipping state '{s['name']}'."
                )
                continue

            if s["slug"] not in slug_to_state:
                state = State(
                    name=s["name"], slug=s["slug"], country_id=country.id
                )
                db.add(state)
                await db.flush()
                slug_to_state[s["slug"]] = state

        # 3. --- Cities ---
        for ci in sample_cities:
            state = slug_to_state.get(ci["state_slug"])
            country = slug_to_country.get(ci["country_slug"])

            if not state or not country:
                continue

            if ci["slug"] not in slug_to_city:
                city = City(
                    name=ci["name"],
                    slug=ci["slug"],
                    state_id=state.id,
                    country_id=country.id,
                )
                db.add(city)
                await db.flush()
                slug_to_city[ci["slug"]] = city

        print("🔄 Generating 30 days of historical gold price data...")
        
        # If no base price data was loaded from JSON, generate defaults using cities
        if not sample_gold_prices and slug_to_city:
            today_str = datetime.now(timezone.utc).strftime("%Y-%m-%dT00:00:00Z")
            sample_gold_prices = [
                {
                    "city_slug": city_slug,
                    "unit": "per gram",
                    "date": today_str,
                    "carat_24k": 14485.0,
                    "carat_22k": 13266.0,
                    "carat_18k": 10860.0,
                    "carat_14k": 8450.0,
                }
                for city_slug in slug_to_city.keys()
            ]

        # Expand sample gold entries into 30 days of data
        expanded_30_day_gold = generate_30_day_history(sample_gold_prices, days=30)

        print("🔄 Processing Gold Prices under Wide Schema...")

        # Pre-load existing (city_id, date) tuples to quickly skip duplicate entries
        res_gold_existing = await db.execute(
            select(GoldPrice.city_id, GoldPrice.date).where(
                GoldPrice.city_id.isnot(None)
            )
        )
        existing_gold_entries = set(res_gold_existing.tuples().all())

        gold_to_add = []
        for g in expanded_30_day_gold:
            # Determine location target (City, State, or Country entry)
            city = slug_to_city.get(g.get("city_slug"))
            state = slug_to_state.get(g.get("state_slug"))
            country = slug_to_country.get(g.get("country_slug"))

            city_id = city.id if city else None
            state_id = (
                city.state_id if city else (state.id if state else None)
            )
            country_id = (
                city.country_id
                if city
                else (
                    state.country_id
                    if state
                    else (country.id if country else None)
                )
            )

            if not (city_id or state_id or country_id):
                continue

            date_obj = parse_date(g["date"])

            # Skip duplicate check for city entries
            if city_id and (city_id, date_obj) in existing_gold_entries:
                continue

            gold = GoldPrice(
                carat_24k=g["carat_24k"],
                carat_22k=g["carat_22k"],
                carat_18k=g["carat_18k"],
                carat_14k=g.get("carat_14k"),
                unit=g.get("unit", "per gram"),
                city_id=city_id,
                state_id=state_id,
                country_id=country_id,
                date=date_obj,
            )
            gold_to_add.append(gold)

            if city_id:
                existing_gold_entries.add((city_id, date_obj))

        if gold_to_add:
            print(
                f"🚀 Inserting {len(gold_to_add)} gold price records (30 days history across cities) into PostgreSQL..."
            )
            # Batch add to prevent memory bottlenecks on large sets
            BATCH_SIZE = 5000
            for i in range(0, len(gold_to_add), BATCH_SIZE):
                db.add_all(gold_to_add[i : i + BATCH_SIZE])
                await db.flush()

        await db.commit()
        print("✅ 30 days of gold data populated successfully!")


if __name__ == "__main__":
    asyncio.run(populate_data())