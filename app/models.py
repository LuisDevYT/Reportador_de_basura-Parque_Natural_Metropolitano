import datetime as dt
from enum import Enum

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, DateTime, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class WasteType(str, Enum):
    PLASTICO = "Plástico"
    VIDRIO = "Vidrio"
    METAL = "Metal"
    PAPEL = "Papel"
    ORGANICO = "Orgánico"
    OTRO = "Otro"


class QuantityLevel(str, Enum):
    POCO = "Poco"
    MEDIO = "Medio"
    MUCHO = "Mucho"


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        index=True,
        nullable=False,
    )
    waste_type: Mapped[str] = mapped_column(String(32), index=True, nullable=False)
    quantity: Mapped[str] = mapped_column(String(16), index=True, nullable=False)
    comment: Mapped[str | None] = mapped_column(Text)
    photo_path: Mapped[str | None] = mapped_column(String(255))
    location = mapped_column(
        Geometry(geometry_type="POINT", srid=4326, spatial_index=True),
        nullable=False,
    )
    in_park: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
