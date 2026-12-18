from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter

from src.application.ports.platform import PlatformClient
from src.domain.enums import Grade
from src.presentation.api.schemas.common import error_responses
from src.presentation.api.schemas.employees import PlatformEmployeeOut

router = APIRouter(prefix="/employees", tags=["employees"])


@router.get(
    "",
    response_model=list[PlatformEmployeeOut],
    responses=error_responses(502),
)
@inject
async def search_employees(
    platform: FromDishka[PlatformClient],
    search: str | None = None,
    grade: Grade | None = None,
) -> list[PlatformEmployeeOut]:
    users = await platform.search_users(search=search)
    employees = [
        u
        for u in users
        if not u.is_student and (grade is None or u.grade == grade)
    ]
    return [
        PlatformEmployeeOut(
            uuid=u.id,
            first_name=u.first_name,
            last_name=u.last_name,
            patronymic=u.patronymic,
            department=u.department,
            grade=u.grade,
        )
        for u in employees
    ]
