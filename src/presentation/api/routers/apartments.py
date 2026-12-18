from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, status

from src.application.use_cases.assigments import SearchAvailableApartmentUseCase
from src.application.use_cases.building import GenerateApartmentUseCase
from src.domain.enums import Grade
from src.domain.services.housing import FloorGradeConfig
from src.presentation.api.schemas.apartments import (
    ApartmentOut,
    AvailableApartmentOut,
    FloorGradeConfigIn,
    GenerationOut,
)
from src.presentation.api.schemas.common import BedOut, PageOut, error_responses

router = APIRouter(tags=["apartments"])


@router.post(
    "/buildings/{building_id}/apartments/generate",
    response_model=GenerationOut,
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(400, 404, 409),
)
@inject
async def generate_apartments(
    building_id: UUID,
    payload: list[FloorGradeConfigIn],
    use_case: FromDishka[GenerateApartmentUseCase],
) -> GenerationOut:
    configs = [
        FloorGradeConfig(
            floor=item.floor,
            grade=item.grade,
            apartments_count=item.apartments_count,
        )
        for item in payload
    ]
    apartments, beds = await use_case.execute(building_id=building_id, items=configs)
    return GenerationOut(
        apartments=[ApartmentOut.model_validate(a) for a in apartments],
        beds=[BedOut.model_validate(b) for b in beds],
    )


@router.get(
    "/apartments/available",
    response_model=PageOut[AvailableApartmentOut],
    responses=error_responses(400, 404),
)
@inject
async def search_available_apartments(
    use_case: FromDishka[SearchAvailableApartmentUseCase],
    building_id: UUID | None = None,
    grade: Grade | None = None,
    limit: int = 20,
    offset: int = 0,
) -> PageOut[AvailableApartmentOut]:
    page = await use_case.execute(
        building_id=building_id,
        grade=grade,
        limit=limit,
        offset=offset,
    )
    return PageOut.model_validate(page)
