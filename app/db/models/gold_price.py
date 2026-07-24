from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional
from sqlalchemy import Integer, String, Float, ForeignKey, DateTime, Index, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

if TYPE_CHECKING:
    from app.db.models.country import Country
    from app.db.models.state import State
    from app.db.models.city import City


class GoldPrice(Base):
    __tablename__ = "gold_prices"

    # Primary Key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Core Carat Rates (Per Gram)
    carat_24k: Mapped[float] = mapped_column(Float, nullable=False)
    carat_22k: Mapped[float] = mapped_column(Float, nullable=False)
    carat_18k: Mapped[float] = mapped_column(Float, nullable=False)
    carat_14k: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # Optional for markets without 14k data

    # Default Unit Context
    unit: Mapped[str] = mapped_column(String(20), nullable=False, default="per gram")

    # Timestamp
    date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True
    )

    # Geographic Foreign Keys
    country_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("countries.id", ondelete="CASCADE"), nullable=True, index=True
    )
    state_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("states.id", ondelete="CASCADE"), nullable=True, index=True
    )
    city_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("cities.id", ondelete="CASCADE"), nullable=True, index=True
    )

    # Relationships
    country: Mapped[Optional["Country"]] = relationship("Country", back_populates="gold_prices")
    state: Mapped[Optional["State"]] = relationship("State", back_populates="gold_prices")
    city: Mapped[Optional["City"]] = relationship("City", back_populates="gold_prices")

    # Table Constraints & Performance Indexes
    __table_args__ = (
        # Guarantees exactly 1 price entry per city per timestamp
        UniqueConstraint("city_id", "date", name="uq_city_date"),
        
        # High-speed historical lookup index
        Index("idx_city_date_desc", "city_id", date.desc()),
    )