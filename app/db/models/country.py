from typing import TYPE_CHECKING
from datetime import datetime, timezone
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, DateTime
from app.db.base import Base

if TYPE_CHECKING:
    from app.db.models.state import State
    from app.db.models.city import City
    from app.db.models.gold_price import GoldPrice

class Country(Base):
    __tablename__ = "countries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    last_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    states: Mapped[list["State"]] = relationship("State", back_populates="country")
    cities: Mapped[list["City"]] = relationship("City", back_populates="country")  # Fixed: list["City"]
    gold_prices: Mapped[list["GoldPrice"]] = relationship("GoldPrice", back_populates="country")