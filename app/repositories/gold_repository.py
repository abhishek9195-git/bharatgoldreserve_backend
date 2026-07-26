from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.city import City
from app.db.models.country import Country
from app.db.models.gold_price import GoldPrice
from app.db.models.state import State


class GoldRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    # --- CRUD Operations ---

    async def get_all(self) -> List[GoldPrice]:
        """Fetches all gold price entries ordered by latest date."""
        stmt = select(GoldPrice).order_by(GoldPrice.date.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        city_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
        date: Optional[datetime] = None,
    ) -> Optional[GoldPrice]:
        """Creates a gold price entry while inheriting state_id and country_id from the city."""
        city_stmt = select(City).where(City.id == city_id)
        res = await self.session.execute(city_stmt)
        city = res.scalar_one_or_none()

        if not city:
            return None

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
        self.session.add(gold)
        await self.session.commit()
        await self.session.refresh(gold)
        return gold

    async def get_by_id(self, gold_id: int) -> Optional[GoldPrice]:
        stmt = select(GoldPrice).where(GoldPrice.id == gold_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def update(
        self,
        gold_id: int,
        carat_24k: Optional[float] = None,
        carat_22k: Optional[float] = None,
        carat_18k: Optional[float] = None,
        carat_14k: Optional[float] = None,
    ) -> Optional[GoldPrice]:
        gold = await self.get_by_id(gold_id)
        if gold:
            if carat_24k is not None:
                gold.carat_24k = carat_24k
            if carat_22k is not None:
                gold.carat_22k = carat_22k
            if carat_18k is not None:
                gold.carat_18k = carat_18k
            if carat_14k is not None:
                gold.carat_14k = carat_14k

            await self.session.commit()
            await self.session.refresh(gold)
        return gold

    async def remove(self, gold_id: int) -> bool:
        gold = await self.get_by_id(gold_id)
        if gold:
            await self.session.delete(gold)
            await self.session.commit()
            return True
        return False

    # --- Location-Specific Creation ---

    async def create_for_city(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        city_id: int,
        state_id: int,
        country_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
        date: Optional[datetime] = None,
    ) -> GoldPrice:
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
        self.session.add(gold)
        await self.session.commit()
        await self.session.refresh(gold)
        return gold

    async def create_for_state(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        state_id: int,
        country_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
        date: Optional[datetime] = None,
    ) -> GoldPrice:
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
        self.session.add(gold)
        await self.session.commit()
        await self.session.refresh(gold)
        return gold

    async def create_for_country(
        self,
        carat_24k: float,
        carat_22k: float,
        carat_18k: float,
        country_id: int,
        carat_14k: Optional[float] = None,
        unit: str = "per gram",
        date: Optional[datetime] = None,
    ) -> GoldPrice:
        gold = GoldPrice(
            carat_24k=carat_24k,
            carat_22k=carat_22k,
            carat_18k=carat_18k,
            carat_14k=carat_14k,
            unit=unit,
            country_id=country_id,
            date=date or datetime.now(timezone.utc),
        )
        self.session.add(gold)
        await self.session.commit()
        await self.session.refresh(gold)
        return gold

    # --- Fetch By Geographic ID ---

    async def fetch_gold_by_city(self, city_id: int) -> List[GoldPrice]:
        stmt = (
            select(GoldPrice)
            .where(GoldPrice.city_id == city_id)
            .order_by(GoldPrice.date.desc())
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def fetch_gold_by_state(self, state_id: int) -> List[GoldPrice]:
        stmt = (
            select(GoldPrice)
            .where(GoldPrice.state_id == state_id)
            .order_by(GoldPrice.date.desc())
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def fetch_gold_by_country(self, country_id: int) -> List[GoldPrice]:
        stmt = (
            select(GoldPrice)
            .where(GoldPrice.country_id == country_id)
            .order_by(GoldPrice.date.desc())
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    # --- Fetch By Slug Handlers ---

    async def get_city_prices(self, slug: str) -> List[GoldPrice]:
        stmt = (
            select(GoldPrice)
            .join(City, GoldPrice.city_id == City.id)
            .where(City.slug == slug)
            .order_by(GoldPrice.date.desc())
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def get_state_prices(self, slug: str) -> List[GoldPrice]:
        stmt = (
            select(GoldPrice)
            .join(State, GoldPrice.state_id == State.id)
            .where(State.slug == slug)
            .order_by(GoldPrice.date.desc())
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def get_country_prices(self, slug: str) -> List[GoldPrice]:
        stmt = (
            select(GoldPrice)
            .join(Country, GoldPrice.country_id == Country.id)
            .where(Country.slug == slug)
            .order_by(GoldPrice.date.desc())
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def get_gold_by_slug(self, slug: str) -> List[GoldPrice]:
        """Dynamic fallback check across City, State, and Country by slug."""
        clean_slug = slug.strip().lower()

        city_prices = await self.get_city_prices(clean_slug)
        if city_prices:
            return city_prices

        state_prices = await self.get_state_prices(clean_slug)
        if state_prices:
            return state_prices

        return await self.get_country_prices(clean_slug)

    # --- Historical Data & Charting API Methods ---

    async def get_slug_history(self, slug: str, days: int = 7) -> List[GoldPrice]:
        """
        Retrieves historical gold prices for any location slug (City, State, or Country)
        limited by `days` count and ordered descending by date.
        """
        clean_slug = slug.strip().lower()

        # 1. Check City
        res_city = await self.session.execute(
            select(City.id).where(City.slug == clean_slug)
        )
        city_id = res_city.scalar_one_or_none()
        if city_id:
            stmt = (
                select(GoldPrice)
                .where(GoldPrice.city_id == city_id)
                .order_by(GoldPrice.date.desc())
                .limit(days)
            )
            res = await self.session.execute(stmt)
            return list(res.scalars().all())

        # 2. Check State
        res_state = await self.session.execute(
            select(State.id).where(State.slug == clean_slug)
        )
        state_id = res_state.scalar_one_or_none()
        if state_id:
            stmt = (
                select(GoldPrice)
                .where(GoldPrice.state_id == state_id)
                .order_by(GoldPrice.date.desc())
                .limit(days)
            )
            res = await self.session.execute(stmt)
            return list(res.scalars().all())

        # 3. Check Country
        res_country = await self.session.execute(
            select(Country.id).where(Country.slug == clean_slug)
        )
        country_id = res_country.scalar_one_or_none()
        if country_id:
            stmt = (
                select(GoldPrice)
                .where(GoldPrice.country_id == country_id)
                .order_by(GoldPrice.date.desc())
                .limit(days)
            )
            res = await self.session.execute(stmt)
            return list(res.scalars().all())

        return []

    async def get_gold_price_latest(self, slug: str) -> Optional[GoldPrice]:
        """Fetch only the single latest gold price entry for a given slug."""
        prices = await self.get_gold_by_slug(slug)
        return prices[0] if prices else None

    async def get_history_by_carat(
        self, slug: str, carat: str, days: int
    ) -> List[dict]:
        """Fetches trailing price trends for a specific carat size."""
        prices = await self.get_slug_history(slug, days=days)
        carat_attr = f"carat_{carat}"

        history = []
        for p in prices:
            val = getattr(p, carat_attr, None)
            if val is not None:
                history.append(
                    {
                        "date": p.date.date().isoformat()
                        if hasattr(p.date, "date")
                        else str(p.date),
                        "price": val,
                        "unit": p.unit,
                    }
                )
        return history