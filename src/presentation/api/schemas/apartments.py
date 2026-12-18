from uuid import UUID

from src.domain.enums import Grade
from src.presentation.api.schemas.common import BedOut, InputModel, OutputModel


class FloorGradeConfigIn(InputModel):
    floor: int
    grade: Grade
    apartments_count: int


class ApartmentOut(OutputModel):
    id: UUID
    building_id: UUID
    number: str
    floor: int
    grade: Grade
    capacity: int


class GenerationOut(OutputModel):
    apartments: list[ApartmentOut]
    beds: list[BedOut]


class AvailableApartmentOut(OutputModel):
    apartment_id: UUID
    building_id: UUID
    building_name: str
    address: str
    number: str
    floor: int
    grade: Grade
    capacity: int
    free_beds: list[BedOut]
