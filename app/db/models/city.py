from typing import TYPE_CHECKING
from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey, DateTime, UniqueConstraint
from app.db.base import Base

if TYPE_CHECKING:
    from app.db.models.state import State
    from app.db.models.country import Country
    from app.db.models.gold_price import GoldPrice

class City(Base):
    __tablename__ = "cities"

    # Enforce uniqueness per state instead of globally across the entire table
    __table_args__ = (
        UniqueConstraint("slug", "state_id", name="uq_cities_slug_state"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    
    # Removed unique=True here, added index=True for fast slug queries
    slug: Mapped[str] = mapped_column(String, nullable=False, index=True) 
    last_updated: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    state_id: Mapped[int] = mapped_column(ForeignKey("states.id"), nullable=False)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)

    # Relationships
    state: Mapped["State"] = relationship("State", back_populates="cities")
    country: Mapped["Country"] = relationship("Country", back_populates="cities")
    gold_prices: Mapped[list["GoldPrice"]] = relationship("GoldPrice", back_populates="city")