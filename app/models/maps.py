from sqlalchemy.orm import (
    DeclarativeBase, Mapped, 
    mapped_column
)
from sqlalchemy import ForeignKey


class Base(DeclarativeBase):
    pass


class City(Base):
    __tablename__ = "cities"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    source_id: Mapped[int] = mapped_column(unique=True, index=True)
    country_id: Mapped[int] = mapped_column(ForeignKey("countries.id"))
    city: Mapped[str]
    city_ascii: Mapped[str]
    lat: Mapped[float]
    lng: Mapped[float]
    population: Mapped[int]


class Country(Base):
    __tablename__ = "countries"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    country: Mapped[str]
    iso2: Mapped[str] = mapped_column(unique=True)

    