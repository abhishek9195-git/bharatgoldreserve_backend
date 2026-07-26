from datetime import datetime, timezone
from typing import TYPE_CHECKING, List

from sqlalchemy import DateTime, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.db.models.country import Country
    from app.db.models.gold_price import GoldPrice
    from app.db.models.state import State


class City(Base):
    __tablename__ = "cities"

    # Enforce uniqueness per state (e.g., "Springfield" can exist in multiple states)
    __table_args__ = (
        UniqueConstraint("slug", "state_id", name="uq_cities_slug_state"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    # Indexed for high-speed slug queries
    slug: Mapped[str] = mapped_column(String(255), nullable=False, index=True)

    last_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    state_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("states.id"), nullable=False, index=True
    )
    country_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("countries.id"), nullable=False, index=True
    )

    # Relationships (Explicitly lazy-loaded to prevent payload bloat)
    state: Mapped["State"] = relationship(
        "State", back_populates="cities", lazy="select"
    )
    country: Mapped["Country"] = relationship(
        "Country", back_populates="cities", lazy="select"
    )
    gold_prices: Mapped[List["GoldPrice"]] = relationship(
        "GoldPrice", back_populates="city", lazy="select"
    )