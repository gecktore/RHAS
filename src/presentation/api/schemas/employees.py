from uuid import UUID

from src.domain.enums import Department, Grade
from src.presentation.api.schemas.common import OutputModel


class PlatformEmployeeOut(OutputModel):
    uuid: UUID
    first_name: str
    last_name: str
    patronymic: str
    department: Department
    grade: Grade | None
