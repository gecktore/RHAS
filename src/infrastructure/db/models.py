from datetime import datetime
from enum import StrEnum
from uuid import UUID

from sqlalchemy import(
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    Uuid
)
from sqlalchemy.orm import Mapped, mapped_column

from src.domain.enums import Grade
from src.infrastructure.db.base import Base

def enum_type(enum_cls: type[StrEnum]) -> Enum:
    return Enum(
        enum_cls,
        name=enum_cls.__name__.lower(),
        native_enum=False,
        create_constraint=True,
        length=10,
        values_callable=lambda e: [m.value for m in e]
    )


class BuildingModel(Base):
    __tablename__ = "buildings"
    __table_args__ = (
        CheckConstraint("floors_count=5", name="floors_count"),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    address: Mapped[str] = mapped_column(String(500), nullable=False)
    floors_count: Mapped[int] = mapped_column(Integer, nullable=False, default=5)


class ApartmentModel(Base):
    __tablename__ = "apartments"
    __table_args__ = (
        UniqueConstraint("building_id", "number", name="uq_apartments_build"),
        CheckConstraint("floor BETWEEN 1 AND 5", name="floor_range"),
        CheckConstraint(
            "(grade = 'ms' AND capacity = 8 and floor IN(1, 2)) OR "
            "(grade = 'c' AND capacity = 4 and floor IN(2, 3)) OR "
            "(grade = 'vs' AND capacity = 2 and floor = 4) OR "
            "(grade = 'gs' AND capacity = 1 and floor = 5)",
            name="grade_floor_capacity",
        )
    )
    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    building_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("buildings.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    number: Mapped[str] = mapped_column(String(32), nullable=False)
    floor: Mapped[int] = mapped_column(Integer, nullable=False)
    grade: Mapped[Grade] = mapped_column(enum_type(Grade), nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False)


class BedModel(Base):
    __tablename__ = "beds"
    __table_args__ = (
        UniqueConstraint("apartment_id", "number", name="uq_beds_apartment"),
        UniqueConstraint("employee_uuid"),
        CheckConstraint("number > 0", name="number_positive"),
        CheckConstraint(
            "(employee_uuid IS NULL) = (occupied_at IS NULL)", 
            name="occupancy_pair"
        ),
    )
    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    apartment_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("apartments.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    number: Mapped[int] = mapped_column(Integer, nullable=False)
    employee_uuid: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    occupied_at: Mapped[datetime| None] = mapped_column(DateTime(), nullable=True)