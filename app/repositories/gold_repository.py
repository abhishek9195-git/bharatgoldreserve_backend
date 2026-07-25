from datetime import datetime, timedelta, timezone
from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.db.models import GoldPrice, City, State, Country


class GoldRepository:
    # --- CRUD Operations ---

    async def get_all(self, db: AsyncSession):
        result = await db.execute(select(GoldPrice))
        return result.scalars().all()

    async def create(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        city_id: int,
        db: AsyncSession,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
        date: Optional[datetime] = None,
    ):
        # Look up the city to inherit state_id and country_id
        result = await db.execute(select(City).where(City.id == city_id))
        city = result.scalar_one_or_none()
        if not city:
            return {"error": "City not found"}

        gold = GoldPrice(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            carat_14k=carat_14k,
            unit=unit,
            city_id=city.id,
            state_id=city.state_id,
            country_id=city.country_id,
            date=date or datetime.now(timezone.utc),
        )
        db.add(gold)
        await db.commit()
        await db.refresh(gold)
        return gold

    async def get_by_id(self, gold_id: int, db: AsyncSession):
        result = await db.execute(select(GoldPrice).where(GoldPrice.id == gold_id))
        return result.scalar_one_or_none()

    async def update(
        self,
        gold_id: int,
        db: AsyncSession,
        carat_24k: Optional[float] = None,
        carat_22k: Optional[float] = None,
        carat_18k: Optional[float] = None,
        carat_14k: Optional[float] = None,
    ):
        result = await db.execute(select(GoldPrice).where(GoldPrice.id == gold_id))
        gold = result.scalar_one_or_none()
        if gold:
            if carat_24k is not None:
                gold.carat_24k = carat_24k
            if carat_22k is not None:
                gold.carat_22k = carat_22k
            if carat_18k is not None:
                gold.carat_18k = carat_18k
            if carat_14k is not None:
                gold.carat_14k = carat_14k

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

    # --- Location Specific Creation ---

    async def create_for_city(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        city_id: int,
        state_id: int,
        country_id: int,
        db: AsyncSession,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
        date: Optional[datetime] = None,
    ):
        gold = GoldPrice(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            carat_14k=carat_14k,
            unit=unit,
            city_id=city_id,
            state_id=state_id,
            country_id=country_id,
            date=date or datetime.now(timezone.utc),
        )
        db.add(gold)
        await db.commit()
        await db.refresh(gold)
        return gold

    async def create_for_state(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        state_id: int,
        country_id: int,
        db: AsyncSession,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
        date: Optional[datetime] = None,
    ):
        gold = GoldPrice(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            carat_14k=carat_14k,
            unit=unit,
            state_id=state_id,
            country_id=country_id,
            date=date or datetime.now(timezone.utc),
        )
        db.add(gold)
        await db.commit()
        await db.refresh(gold)
        return gold

    async def create_for_country(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        country_id: int,
        db: AsyncSession,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
        date: Optional[datetime] = None,
    ):
        gold = GoldPrice(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            carat_14k=carat_14k,
            unit=unit,
            country_id=country_id,
            date=date or datetime.now(timezone.utc),
        )
        db.add(gold)
        await db.commit()
        await db.refresh(gold)
        return gold

    # --- Fetch By Geographic ID ---

    async def fetch_gold_by_city(self, city_id: int, db: AsyncSession):
        result = await db.execute(
            select(GoldPrice)
            .where(GoldPrice.city_id == city_id)
            .order_by(GoldPrice.date.desc())
        )
        return result.scalars().all()

    async def fetch_gold_by_state(self, state_id: int, db: AsyncSession):
        result = await db.execute(
            select(GoldPrice)
            .where(GoldPrice.state_id == state_id)
            .order_by(GoldPrice.date.desc())
        )
        return result.scalars().all()

    async def fetch_gold_by_country(self, country_id: int, db: AsyncSession):
        result = await db.execute(
            select(GoldPrice)
            .where(GoldPrice.country_id == country_id)
            .order_by(GoldPrice.date.desc())
        )
        return result.scalars().all()

    # --- Fetch By Slug Handlers ---

    async def get_city_prices(self, slug: str, db: AsyncSession):
        result = await db.execute(
            select(GoldPrice)
            .join(City)
            .where(City.slug == slug)
            .order_by(GoldPrice.date.desc())
        )
        return result.scalars().all()

    async def get_state_prices(self, slug: str, db: AsyncSession):
        result = await db.execute(
            select(GoldPrice)
            .join(State)
            .where(State.slug == slug)
            .order_by(GoldPrice.date.desc())
        )
        return result.scalars().all()

    async def get_country_prices(self, slug: str, db: AsyncSession):
        result = await db.execute(
            select(GoldPrice)
            .join(Country)
            .where(Country.slug == slug)
            .order_by(GoldPrice.date.desc())
        )
        return result.scalars().all()

    async def get_gold_by_slug(self, slug: str, db: AsyncSession):
        """Dynamic fallback check across City, State, and Country by slug."""
        city_prices = await self.get_city_prices(slug, db)
        if city_prices:
            return city_prices

        state_prices = await self.get_state_prices(slug, db)
        if state_prices:
            return state_prices

        country_prices = await self.get_country_prices(slug, db)
        if country_prices:
            return country_prices

        return None

    # --- Historical Data & Charting API Methods ---
    async def get_city_history(
            self,
            slug: str,
            limit,
            db: AsyncSession
        ) -> List[GoldPrice]:
            """
            Retrieves historical gold prices for a specific city slug up to `limit` days.
            Ordered descending by date (most recent first).
            """
            stmt = (
                select(GoldPrice)
                .join(City, GoldPrice.city_id == City.id)
                .where(City.slug == slug)
                .order_by(GoldPrice.date.desc())
                .limit(limit)
            )

            result = await db.execute(stmt)
            return result.scalars().all()

    async def get_slug_history(
        self,
        slug: str,
        limit,
        db: AsyncSession
    ) -> List[GoldPrice]:
        """
        Retrieves historical gold prices for any location slug (City, State, or Country).
        
        1. Checks if the slug is a City -> fetches by GoldPrice.city_id
        2. Checks if the slug is a State -> fetches by GoldPrice.state_id
        3. Checks if the slug is a Country -> fetches by GoldPrice.country_id
        
        Ordered descending by date (most recent first).
        """
        clean_slug = slug.strip().lower()

        # 1. Check if slug belongs to a City
        res_city = await db.execute(select(City.id).where(City.slug == clean_slug))
        city_id = res_city.scalar_one_or_none()

        if city_id:
            stmt = (
                select(GoldPrice)
                .where(GoldPrice.city_id == city_id)
                .order_by(GoldPrice.date.desc())
                .limit(limit)
            )
            result = await db.execute(stmt)
            return list(result.scalars().all())

        # 2. Check if slug belongs to a State
        res_state = await db.execute(select(State.id).where(State.slug == clean_slug))
        state_id = res_state.scalar_one_or_none()

        if state_id:
            stmt = (
                select(GoldPrice)
                .where(GoldPrice.state_id == state_id)
                .order_by(GoldPrice.date.desc())
                .limit(limit)
            )
            result = await db.execute(stmt)
            return list(result.scalars().all())

        # 3. Check if slug belongs to a Country
        res_country = await db.execute(select(Country.id).where(Country.slug == clean_slug))
        country_id = res_country.scalar_one_or_none()

        if country_id:
            stmt = (
                select(GoldPrice)
                .where(GoldPrice.country_id == country_id)
                .order_by(GoldPrice.date.desc())
                .limit(limit)
            )
            result = await db.execute(stmt)
            return list(result.scalars().all())

        return []
    
    async def get_gold_price_history(self, slug: str, db: AsyncSession):
        """
        Fetch gold price records for a given slug (city/state/country),
        returning formatted objects directly without grouping overhead.
        """
        prices = await self.get_gold_by_slug(slug, db)
        if not prices:
            return []

        return [
            {
                "date": p.date.date().isoformat() if hasattr(p.date, "date") else str(p.date),
                "24k": p.carat_24k,
                "22k": p.carat_22k,
                "18k": p.carat_18k,
                "14k": p.carat_14k,
                "unit": p.unit,
            }
            for p in prices
        ]

    async def get_gold_price_latest(self, slug: str, db: AsyncSession):
        """
        Fetch only the single latest gold price entry for a given slug.
        """
        prices = await self.get_gold_by_slug(slug, db)
        if not prices:
            return None

        # Sorted by date desc in SQL, so position 0 is latest
        latest = prices[0]
        return {
            "date": latest.date.date().isoformat() if hasattr(latest.date, "date") else str(latest.date),
            "carat_24k": latest.carat_24k,
            "carat_22k": latest.carat_22k,
            "carat_18k": latest.carat_18k,
            "carat_14k": latest.carat_14k,
            "unit": latest.unit,
        }

