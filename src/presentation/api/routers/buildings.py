from uuid import UUID

from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, Response, status

from src.application.use_cases.building import (
    CreateBuildingUseCase,
    DeleteBuildingUseCase,
    GetBuildingUseCase,
    ListBuildingUseCase,
    UpdateBuildingUseCase,
)
from src.presentation.api.schemas.buildings import (
    BuildingIn,
    BuildingOut,
    BuildingPatch,
)
from src.presentation.api.schemas.common import PageOut, error_responses

router = APIRouter(prefix="/buildings", tags=["buildings"])


@router.post(
    "",
    response_model=BuildingOut,
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(400),
)
@inject
async def create_building(
    payload: BuildingIn,
    use_case: FromDishka[CreateBuildingUseCase],
) -> BuildingOut:
    building = await use_case.execute(name=payload.name, address=payload.address)
    return BuildingOut.model_validate(building)


@router.get(
    "",
    response_model=PageOut[BuildingOut],
    responses=error_responses(400),
)
@inject
async def list_buildings(
    use_case: FromDishka[ListBuildingUseCase],
    limit: int = 20,
    offset: int = 0,
) -> PageOut[BuildingOut]:
    page = await use_case.execute(limit=limit, offset=offset)
    return PageOut.model_validate(page)


@router.get(
    "/{building_id}",
    response_model=BuildingOut,
    responses=error_responses(404),
)
@inject
async def get_building(
    building_id: UUID,
    use_case: FromDishka[GetBuildingUseCase],
) -> BuildingOut:
    building = await use_case.execute(building_id)
    return BuildingOut.model_validate(building)


@router.patch(
    "/{building_id}",
    response_model=BuildingOut,
    responses=error_responses(400, 404),
)
@inject
async def update_building(
    building_id: UUID,
    payload: BuildingPatch,
    use_case: FromDishka[UpdateBuildingUseCase],
) -> BuildingOut:
    building = await use_case.execute(building_id=building_id, **payload.changes())
    return BuildingOut.model_validate(building)


@router.delete(
    "/{building_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=error_responses(404, 409),
)
@inject
async def delete_building(
    building_id: UUID,
    use_case: FromDishka[DeleteBuildingUseCase],
) -> Response:
    await use_case.execute(building_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)