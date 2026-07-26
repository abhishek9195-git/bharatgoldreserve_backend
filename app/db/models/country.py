from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

if TYPE_CHECKING:
    from app.db.models.city import City
    from app.db.models.gold_price import GoldPrice
    from app.db.models.state import State


class Country(Base):
    __tablename__ = "countries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)
    last_updated: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships kept for ORM integrity, but won't be queried eagerly
    states: Mapped[list["State"]] = relationship(
        "State", back_populates="country", cascade="all, delete-orphan"
    )
    cities: Mapped[list["City"]] = relationship(
        "City", back_populates="country", cascade="all, delete-orphan"
    )
    gold_prices: Mapped[list["GoldPrice"]] = relationship(
        "GoldPrice", back_populates="country", cascade="all, delete-orphan"
    )