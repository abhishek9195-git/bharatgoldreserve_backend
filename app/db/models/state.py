from typing import TYPE_CHECKING
from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey, DateTime, UniqueConstraint
from app.db.base import Base

if TYPE_CHECKING:
    from app.db.models.country import Country
    from app.db.models.city import City
    from app.db.models.gold_price import GoldPrice

class State(Base):
    __tablename__ = "states"

    # Guarantees state slugs are unique within a country, not globally
    __table_args__ = (
        UniqueConstraint("slug", "country_id", name="uq_states_slug_country"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    
    # Removed unique=True, added index=True for fast routing/lookup queries
    slug: Mapped[str] = mapped_column(String, nullable=False, index=True)
    
    last_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"), nullable=False)

    # Relationships
    country: Mapped["Country"] = relationship("Country", back_populates="states")
    cities: Mapped[list["City"]] = relationship("City", back_populates="state")
    gold_prices: Mapped[list["GoldPrice"]] = relationship("GoldPrice", back_populates="state")