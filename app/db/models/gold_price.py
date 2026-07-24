from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey, DateTime
from app.db.base import Base
from datetime import datetime, timezone

if TYPE_CHECKING:
    from app.db.models.country import Country
    from app.db.models.state import State
    from app.db.models.city import City

class GoldPrice(Base):
    __tablename__ = "gold_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    carat: Mapped[str] = mapped_column(String, nullable=False)       # e.g. "22k", "24k"
    price: Mapped[int] = mapped_column(Integer, nullable=False)      # numeric price
    unit: Mapped[str] = mapped_column(String, nullable=False)        # e.g. "per gram"

    date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    country_id: Mapped[int | None] = mapped_column(ForeignKey("countries.id"), nullable=True)
    state_id: Mapped[int | None] = mapped_column(ForeignKey("states.id"), nullable=True)
    city_id: Mapped[int | None] = mapped_column(ForeignKey("cities.id"), nullable=True)

    # Relationships
    country: Mapped["Country"] = relationship("Country", back_populates="gold_prices")
    state: Mapped["State"] = relationship("State", back_populates="gold_prices")
    city: Mapped["City"] = relationship("City", back_populates="gold_prices")
