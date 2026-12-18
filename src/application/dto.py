from dataclasses import dataclass
from uuid import UUID

from src.domain.entities.bed import Bed
from src.domain.enums import Grade


@dataclass(frozen=True)
class AvailableApartmentItem:
    apartment_id: UUID
    building_id: UUID
    building_name: str
    address: str
    number: str
    floor: int
    grade: Grade
    capacity: int
    free_beds: list[Bed]

@dataclass(frozen=True)
class Page[T]:
    items: list[T]
    total: int
    limit: int
    offset: int