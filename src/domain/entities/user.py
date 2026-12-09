from dataclasses import dataclass, field
from uuid import UUID
from typing import Literal, Optional

@dataclass
class User:
    id: UUID
    hrp_uuid: UUID
    max_id: int
    chat_id: int
    first_name: str
    last_name: str
    patronymic: str
    is_student: str
    age: int
    course: Literal[1, 2, 3, 4] = field(default=1)
    specialization: Optional[Specialization]
    