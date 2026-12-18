from uuid import UUID

from src.presentation.api.schemas.common import InputModel


class ManualAssignmentIn(InputModel):
    employee_uuid: UUID
    bed_id: UUID


class AutoAssignmentIn(InputModel):
    employee_uuid: UUID
    building_id: UUID | None = None
