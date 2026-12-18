from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID

from src.domain.errors import ValidationError


@dataclass
class Bed:
    id: UUID
    apartment_id: UUID
    number: int
    employee_uuid: Optional[UUID] = None
    occupied_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        if isinstance(self.number, bool) or self.number <= 0:
            raise ValidationError("Номер места должен быть положительным целым числом")
        if (self.employee_uuid is None) != (self.occupied_at is None):
            raise ValidationError(
                "Поля employee_uuid и occupied_at должны быть заполнены или пусты одновременно"
            )

    @property
    def is_free(self) -> bool:
        return self.employee_uuid is None