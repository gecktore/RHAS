from dataclasses import dataclass
from uuid import UUID

from src.domain.enums import Grade
from src.domain.errors import ValidationError

@dataclass
class Apartment:
    id: UUID
    building_id: UUID
    number: str
    floor: str
    grade: Grade
    capacity: int

    def __post_init__(self) -> None:
        if not self.number.strip():
            raise ValidationError("Номер квартиры не может быть пустым")
        if self.floor not in self.grade.allowed_floor:
            raise ValidationError(
                f"Этаж {self.floor} недопустим для грейда {self.grade}"
            )
        if self.capacity != self.grade.capacity:
            raise ValidationError(
                f"Вместимость {self.capacity} не соответствует грейду {self.grade}"
            )