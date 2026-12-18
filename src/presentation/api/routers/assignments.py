from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, status

from src.application.use_cases.assigments import (
    AssignAutomaticallyUseCase,
    AssignManuallyUseCase,
)
from presentation.api.schemas.assignments import (
    AutoAssignmentIn,
    ManualAssignmentIn,
)
from src.presentation.api.schemas.common import BedOut, error_responses

router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.post(
    "/manual",
    response_model=BedOut,
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(400, 404, 409, 502),
)
@inject
async def assign_manually(
    payload: ManualAssignmentIn,
    use_case: FromDishka[AssignManuallyUseCase],
) -> BedOut:
    bed = await use_case.execute(
        employee_uuid=payload.employee_uuid,
        bed_id=payload.bed_id,
    )
    return BedOut.model_validate(bed)


@router.post(
    "/auto",
    response_model=BedOut,
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(400, 404, 409, 502),
)
@inject
async def assign_automatically(
    payload: AutoAssignmentIn,
    use_case: FromDishka[AssignAutomaticallyUseCase],
) -> BedOut:
    bed = await use_case.execute(
        employee_uuid=payload.employee_uuid,
        building_id=payload.building_id,
    )
    return BedOut.model_validate(bed)
