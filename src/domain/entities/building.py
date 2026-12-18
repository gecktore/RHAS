from uuid import UUID
from dataclasses import dataclass

from src.domain.errors import ValidationError


@dataclass
class Building:
    id: UUID
    name: str
    address: str
    floors_count: int = 5

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValidationError("Название дома не может быть пустым")
        if not self.address.strip():
            raise ValidationError("Адрес дома не может быть пустым")
        if self.floors_count != 5:
            raise ValidationError("Дом должен состоять ровно из 5 этажей")