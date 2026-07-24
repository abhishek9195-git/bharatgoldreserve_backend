from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models import GoldPrice, City, State, Country
from sqlalchemy.orm import selectinload
from collections import defaultdict
from datetime import datetime, timedelta, timezone

class GoldRepository:
    # --- CRUD ---

    async def get_all(self, db: AsyncSession):
        result = await db.execute(
            select(GoldPrice)
        )
        return result.scalars().all()
        
    async def create(
        self,
        carat: str,
        price: int,
        unit: str,
        city_id: int,
        db: AsyncSession
    ):
        # Look up the city to get its state and country
        result = await db.execute(select(City).where(City.id == city_id))
        city = result.scalar_one_or_none()
        if not city:
            return {"error": "City not found"}

        gold = GoldPrice(
            carat=carat,
            price=price,
            unit=unit,
            city_id=city.id,
            state_id=city.state_id,
            country_id=city.country_id
        )
        db.add(gold)
        await db.commit()
        await db.refresh(gold)
        return gold

    async def get_by_id(self, gold_id: int, db: AsyncSession):
        result = await db.execute(select(GoldPrice).where(GoldPrice.id == gold_id))
        return result.scalar_one_or_none()

    async def update(self, gold_id: int, price: int, db: AsyncSession):
        result = await db.execute(select(GoldPrice).where(GoldPrice.id == gold_id))
        gold = result.scalar_one_or_none()
        if gold:
            gold.price = price
            await db.commit()
            await db.refresh(gold)
        return gold

    async def remove(self, gold_id: int, db: AsyncSession):
        result = await db.execute(select(GoldPrice).where(GoldPrice.id == gold_id))
        gold = result.scalar_one_or_none()
        if gold:
            await db.delete(gold)
            await db.commit()
        return gold

    # --- Website Scenarios ---
    async def fetch_gold_by_city(self, city_id: int, db: AsyncSession):
        result = await db.execute(select(GoldPrice).where(GoldPrice.city_id == city_id))
        return result.scalars().all()

    async def fetch_gold_by_state(self, state_id: int, db: AsyncSession):
        result = await db.execute(select(GoldPrice).where(GoldPrice.state_id == state_id))
        return result.scalars().all()

    async def fetch_gold_by_country(self, country_id: int, db: AsyncSession):
        result = await db.execute(select(GoldPrice).where(GoldPrice.country_id == country_id))
        return result.scalars().all()

    async def fetch_gold_by_city_and_carat(self, city_id: int, carat: str, db: AsyncSession):
        result = await db.execute(
            select(GoldPrice).where(GoldPrice.city_id == city_id, GoldPrice.carat == carat)
        )
        return result.scalars().all()
    
    # --- City level ---
    async def create_for_city(self, carat: str, price: int, unit: str,
                              city_id: int, state_id: int, country_id: int, db: AsyncSession):
        gold = GoldPrice(carat=carat, price=price, unit=unit,
                         city_id=city_id, state_id=state_id, country_id=country_id)
        db.add(gold)
        await db.commit()
        await db.refresh(gold)
        return gold

    # --- State level ---
    async def create_for_state(self, carat: str, price: int, unit: str,
                               state_id: int, country_id: int, db: AsyncSession):
        gold = GoldPrice(carat=carat, price=price, unit=unit,
                         state_id=state_id, country_id=country_id)
        db.add(gold)
        await db.commit()
        await db.refresh(gold)
        return gold

    # --- Country level ---
    async def create_for_country(self, carat: str, price: int, unit: str,
                                 country_id: int, db: AsyncSession):
        gold = GoldPrice(carat=carat, price=price, unit=unit,
                         country_id=country_id)
        db.add(gold)
        await db.commit()
        await db.refresh(gold)
        return gold
    
    async def get_city_prices(self, slug: str):
        result = await self.db.execute(
            select(GoldPrice).join(City).where(City.slug == slug)
        )
        return result.scalars().all()

    async def get_state_prices(self, slug: str):
        result = await self.db.execute(
            select(GoldPrice).join(State).where(State.slug == slug)
        )
        return result.scalars().all()

    async def get_country_prices(self, slug: str):
        result = await self.db.execute(
            select(GoldPrice).join(Country).where(Country.slug == slug)
        )
        return result.scalars().all()
    
    async def get_gold_by_slug(self, slug: str, db: AsyncSession):
            # Try city
            result = await db.execute(
                select(GoldPrice).join(City).where(City.slug == slug)
            )
            city_prices = result.scalars().all()
            if city_prices:
                return city_prices

            # Try state
            result = await db.execute(
                select(GoldPrice).join(State).where(State.slug == slug)
            )
            state_prices = result.scalars().all()
            if state_prices:
                return state_prices

            # Try country
            result = await db.execute(
                select(GoldPrice).join(Country).where(Country.slug == slug)
            )
            country_prices = result.scalars().all()
            if country_prices:
                return country_prices

            return None
    
    async def get_metal_prices_by_slug(self, slug: str, db: AsyncSession):
        # Try city
        result = await db.execute(
            select(City)
            .options(
                selectinload(City.gold_prices),
             #   selectinload(City.silver_prices),
             #   selectinload(City.platinum_prices)
            )
            .where(City.slug == slug)
        )
        city = result.scalar_one_or_none()
        if city:
            return {
                "slug": slug,
                "name": city.name,
                "last_updated": city.last_updated,
                "gold_prices": city.gold_prices,
            #    "silver_prices": city.silver_prices,
             #   "platinum_prices": city.platinum_prices,
            }

        # Try state
        result = await db.execute(
            select(State)
            .options(
                selectinload(State.gold_prices),
             #   selectinload(State.silver_prices),
             #   selectinload(State.platinum_prices)
            )
            .where(State.slug == slug)
        )
        state = result.scalar_one_or_none()
        if state:
            return {
                "slug": slug,
                "name": state.name,
                "last_updated": state.last_updated,
                "gold_prices": state.gold_prices,
             #   "silver_prices": state.silver_prices,
              #  "platinum_prices": state.platinum_prices,
            }

        # Try country
        result = await db.execute(
            select(Country)
            .options(
                selectinload(Country.gold_prices),
             #   selectinload(Country.silver_prices),
             #   selectinload(Country.platinum_prices)
            )
            .where(Country.slug == slug)
        )
        country = result.scalar_one_or_none()
        if country:
            return {
                "slug": slug,
                "name": country.name,
                "last_updated": country.last_updated,
                "gold_prices": country.gold_prices,
             #   "silver_prices": country.silver_prices,
             #   "platinum_prices": country.platinum_prices,
            }

        return None
    
    async def get_gold_price_history(self, slug: str, db: AsyncSession):
        """
        Fetch gold prices for a given slug (city/state/country),
        grouped by date with 24K and 22K prices side by side.
        """

        # Try city
        result = await db.execute(
            select(City)
            .options(selectinload(City.gold_prices))
            .where(City.slug == slug)
        )
        city = result.scalar_one_or_none()
        if city:
            return self._group_prices_by_date(city.gold_prices)

        # Try state
        result = await db.execute(
            select(State)
            .options(selectinload(State.gold_prices))
            .where(State.slug == slug)
        )
        state = result.scalar_one_or_none()
        if state:
            return self._group_prices_by_date(state.gold_prices)

        # Try country
        result = await db.execute(
            select(Country)
            .options(selectinload(Country.gold_prices))
            .where(Country.slug == slug)
        )
        country = result.scalar_one_or_none()
        if country:
            return self._group_prices_by_date(country.gold_prices)

        return []
    
    def _group_prices_by_date(self, prices: list[GoldPrice]):
        """
        Helper: group prices by date, return dicts with Date, 24K, 22K, 18K, 14K.
        """
        grouped = {}
        for p in prices:
            # Normalize date key
            date_key = p.date.date() if hasattr(p.date, "date") else p.date
            if date_key not in grouped:
                grouped[date_key] = {
                    "date": str(date_key),
                    "24k": None,
                    "22k": None,
                    "18k": None,
                    "14k": None,
                }

            if p.carat.lower() == "24k":
                grouped[date_key]["24k"] = p.price
            elif p.carat.lower() == "22k":
                grouped[date_key]["22k"] = p.price
            elif p.carat.lower() == "18k":
                grouped[date_key]["18k"] = p.price
            elif p.carat.lower() == "14k":
                grouped[date_key]["14k"] = p.price

        # Return sorted list by date descending
        return sorted(grouped.values(), key=lambda x: x["date"], reverse=True)

    async def get_gold_price_latest(self, slug: str, db: AsyncSession):
        """
        Fetch only the latest gold price for each carat type
        for a given slug (city/state/country).
        """
        prices = await self.get_gold_by_slug(slug, db)
        if not prices:
            return []

        latest_by_carat = {}
        for p in prices:
            # normalize date
            date_val = p.date if isinstance(p.date, datetime) else datetime.fromisoformat(str(p.date))
            if p.carat not in latest_by_carat or date_val > latest_by_carat[p.carat].date:
                latest_by_carat[p.carat] = p

        # return as list of dicts
        return [
            {
                "carat": carat,
                "price": gold.price,
                "unit": gold.unit,
                "date": str(gold.date),
            }
            for carat, gold in latest_by_carat.items()
        ]
    
    async def get_historical_state_price_by_slug_and_carat(
        self, slug: str, carat: str, numberOfDays: int, db: AsyncSession
    ):
        """
        Fetch historical gold prices for a given state slug and carat type,
        limited to the last `numberOfDays`.
        """
        cutoff_date = datetime.utcnow() - timedelta(days=numberOfDays)

        result = await db.execute(
            select(State)
            .options(selectinload(State.gold_prices))
            .where(State.slug == slug)
        )
        state = result.scalar_one_or_none()
        if state:
            return sorted(
                [
                    gp for gp in state.gold_prices
                    if gp.carat.lower() == carat.lower() and gp.date >= cutoff_date
                ],
                key=lambda gp: gp.date,
                reverse=True,
            )
        return []

    async def get_historical_country_price_by_slug_and_carat(
        self, slug: str, carat: str, numberOfDays: int, db: AsyncSession
    ):
        """
        Fetch historical gold prices for a given country slug and carat type,
        limited to the last `numberOfDays`.
        """
        cutoff_date = datetime.utcnow() - timedelta(days=numberOfDays)

        result = await db.execute(
            select(Country)
            .options(selectinload(Country.gold_prices))
            .where(Country.slug == slug)
        )
        country = result.scalar_one_or_none()
        if country:
            return sorted(
                [
                    gp for gp in country.gold_prices
                    if gp.carat.lower() == carat.lower() and gp.date >= cutoff_date
                ],
                key=lambda gp: gp.date,
                reverse=True,
            )
        return []
    

    async def get_gold_price_history_by_city_slug_carat_and_number_of_days1(
        self, slug: str, carat: str, number_of_days: int, db: AsyncSession
    ):
        """
        Fetch historical gold prices for a given city slug,
        limited to the last `number_of_days`, grouped by date with carats pivoted.
        """

        cutoff_date = datetime.now(timezone.utc) - timedelta(days=number_of_days)

        result = await db.execute(
            select(GoldPrice)
            .join(City)
            .where(City.slug == slug)
            .where(GoldPrice.date >= cutoff_date)
            .order_by(GoldPrice.date.desc())
        )
        prices = result.scalars().all()

        grouped = defaultdict(lambda: {"24k": None, "22k": None, "18k": None, "14k": None})
        for gp in prices:
            date_key = gp.date.date().isoformat()
            grouped[date_key][gp.carat.lower()] = gp.price

        history = [
            {
                "date": date_key,
                "24k": values["24k"],
                "22k": values["22k"],
                "18k": values["18k"],
                "14k": values["14k"],
            }
            for date_key, values in grouped.items()
        ]
        history.sort(key=lambda x: x["date"], reverse=True)
        return history
    
    async def get_gold_price_history_by_slug_carat_and_number_of_days(
        self, slug: str, carat: str, number_of_days: int, db: AsyncSession
    ):
        """
        Fetch historical gold prices for a given slug (city/state/country) and carat type,
        limited to the last `number_of_days`.
        """

        cutoff_date = datetime.now(timezone.utc) - timedelta(days=number_of_days)

        # --- Try City ---
        result = await db.execute(
            select(GoldPrice)
            .join(City)
            .where(City.slug == slug)
            .where(GoldPrice.carat.ilike(carat))
            .where(GoldPrice.date >= cutoff_date)
            .order_by(GoldPrice.date.desc())
        )
        prices = result.scalars().all()
        if prices:
            return [
                {"date": gp.date.date().isoformat(), "price": gp.price}
                for gp in prices
            ]

        # --- Try State ---
        result = await db.execute(
            select(GoldPrice)
            .join(State)
            .where(State.slug == slug)
            .where(GoldPrice.carat.ilike(carat))
            .where(GoldPrice.date >= cutoff_date)
            .order_by(GoldPrice.date.desc())
        )
        prices = result.scalars().all()
        if prices:
            return [
                {"date": gp.date.date().isoformat(), "price": gp.price}
                for gp in prices
            ]

        # --- Try Country ---
        result = await db.execute(
            select(GoldPrice)
            .join(Country)
            .where(Country.slug == slug)
            .where(GoldPrice.carat.ilike(carat))
            .where(GoldPrice.date >= cutoff_date)
            .order_by(GoldPrice.date.desc())
        )
        prices = result.scalars().all()
        if prices:
            return [
                {"date": gp.date.date().isoformat(), "price": gp.price}
                for gp in prices
            ]

        return []