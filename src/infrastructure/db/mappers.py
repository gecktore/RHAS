from datetime import datetime, timezone

from src.domain.entities.apartment import Apartment
from src.domain.entities.bed import Bed
from src.domain.entities.building import Building
from src.domain.enums import Grade
from src.infrastructure.db.models import ApartmentModel, BedModel, BuildingModel


def to_db_datetime(value: datetime) -> datetime:
    return value.astimezone(timezone.utc).replace(tzinfo=None)

def from_db_datetime(value:datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc)

def _opt_to_db(value: datetime | None) -> datetime | None:
    return to_db_datetime(value) if value is not None else None

def _opt_from_db(value: datetime | None) -> datetime | None:
    return  from_db_datetime(value) if value is not None else None

def building_to_entity(m :BuildingModel) -> Building:
    return Building(
        id=m.id,
        name=m.name,
        address=m.address,
        floors_count=m.floors_count,
    )

def building_to_model(e: Building, m: BuildingModel | None = None) -> BuildingModel:
    m = m or BuildingModel(id=e.id)
    m.name = e.name
    m.address = e.address
    m.floors_count = e.floors_count
    return m

def apartment_to_entity(m: ApartmentModel) -> Apartment:
    return Apartment(
        id=m.id,
        building_id=m.building_id,
        number=m.number,
        floor=m.floor,
        grade=Grade(m.grade),
        capacity=m.capacity,
    )

def apartment_to_model(e: Apartment, m: ApartmentModel | None = None) -> ApartmentModel:
    m = m or ApartmentModel(id=e.id)
    m.building_id = e.building_id
    m.number = e.number
    m.floor = e.floor
    m.grade = e.grade
    m.capacity = e.capacity
    return m

def bed_to_entity(m: BedModel) -> Bed:
    return Bed(
        id=m.id,
        apartment_id=m.apartment_id,
        number=m.number,
        employee_uuid=m.employee_uuid,
        occupied_at=_opt_from_db(m.occupied_at)
    )

def bed_to_model(e: Bed, m: BedModel | None = None) -> BedModel:
    m = m or BedModel(id=e.id)
    m.apartment_id = e.apartment_id
    m.number = e.number
    m.employee_uuid = e.employee_uuid
    m.occupied_at = _opt_to_db(e.occupied_at)
    return m