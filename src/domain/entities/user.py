from dataclasses import dataclass
from uuid import UUID
from typing import Literal, Optional

from src.domain.entities.specialization import Specialization
from src.domain.enums import Grade, Department


@dataclass
class User:
    id: UUID
    hrp_uuid: UUID
    max_id: int
    chat_id: int
    first_name: str
    last_name: str
    patronymic: str
    is_student: bool
    age: int
    specialization: Optional[Specialization]
    department: Department
    grade: Optional[Grade]
    course: Literal[1, 2, 3, 4] = 1