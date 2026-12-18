from datetime import datetime, timezone
from uuid import UUID

from src.application.dto import AvailableApartmentItem, Page
from src.application.ports.platform import PlatformClient
from src.application.ports.storage import UnitOfWork
from src.domain.entities.bed import Bed
from src.domain.enums import Grade
from src.domain.errors import(
    BedAlreadyOccupiedError,
    BedNotFoundError,
    BuildingNotFoundError,
    EmployeeAlreadyAssignedError,
    GradeMismatchError,
    NoAvailableBedsError,
    StudentPermissiontError,
    ValidationError
)
from src.domain.services.housing import AssigmentPolicy


class SearchAvailableApartmentUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(
            self,
            building_id: UUID | None = None,
            grade: Grade | None = None,
            limit: int = 20,
            offset: int = 0
    ) -> Page[AvailableApartmentItem]:
        if limit <= 0 or limit > 100:
            raise ValidationError("Параметр limit должен быть в диапазоне от 1 до 100")
        if offset < 0:
            raise ValidationError("Параметр offset не может быть отрицательным")
        async with self._uow as tx:
            if building_id is not None and await tx.buildings.get(building_id) is None:
                raise BuildingNotFoundError()

            items, total = await tx.apartments.search_available(
                building_id=building_id,
                grade=grade,
                limit=limit,
                offset=offset
            )
            return Page(items=items, total=total, limit=limit, offset=offset)

class AssignManuallyUseCase:
    def __init__(
        self,
        uow: UnitOfWork,
        platform: PlatformClient,
        policy: AssigmentPolicy
    ) -> None:
        self._uow = uow
        self._platform = platform
        self._policy = policy

    async def execute(self, employee_uuid: UUID, bed_id: UUID) -> Bed:
        user = await self._platform.get_user(employee_uuid)

        async with self._uow as tx:
            bed = await tx.beds.get_for_update(bed_id)
            if bed is None:
                raise BedNotFoundError()

            apartment = await tx.apartments.get(bed.apartment_id)
            if apartment is None:
                raise BedNotFoundError("Квартира для выбранного места не найдена")

            self._policy.validate(user=user, apartment=apartment, bed=bed)

            if await tx.beds.is_employee_assigned(user.id):
                raise EmployeeAlreadyAssignedError()

            assigned = Bed(
                id=bed.id,
                apartment_id=bed.apartment_id,
                number=bed.number,
                employee_uuid=user.id,
                occupied_at=datetime.now(timezone.utc)
            )
            await tx.beds.save(assigned)
            await tx.commit()
            return assigned

class AssignAutomaticallyUseCase:
    def __init__(
        self,
        uow: UnitOfWork,
        platform: PlatformClient,
        policy: AssigmentPolicy,
        search: SearchAvailableApartmentUseCase
    ) -> None:
        self._uow = uow
        self._platform = platform
        self._policy = policy
        self._search = search

    async def execute(
        self,
        employee_uuid: UUID,
        building_id: UUID | None = None
    ) -> Bed:
        user = await self._platform.get_user(employee_uuid)
        if user.is_student:
            raise StudentPermissiontError()
        if user.grade is None:
            raise GradeMismatchError("У сотрудника не указан грейд")

        offset = 0
        page_size = 50
        while True:
            page = await self._search.execute(
                building_id=building_id,
                grade=user.grade,
                limit=page_size,
                offset=offset
            )
            if not page.items:
                raise NoAvailableBedsError()

            # Сначала квартиры, где меньше всего свободных мест (дозаселяем уже начатые),
            # затем по этажу и номеру квартиры

            homeless = sorted(
                page.items,
                key=lambda item: (len(item.free_beds), item.floor, int(item.number)),
            )

            for houseless in homeless:
                for free_bed in sorted(houseless.free_beds, key=lambda b: b.number):
                    async with self._uow as tx:
                        bed = await tx.beds.get_for_update(free_bed.id)
                        if bed is None:
                            continue

                        apartment = await tx.apartments.get(bed.apartment_id)
                        if apartment is None:
                            continue

                        try: 
                            self._policy.validate(user=user, apartment=apartment, bed=bed)
                        except BedAlreadyOccupiedError:
                            continue

                        if await tx.beds.is_employee_assigned(user.id):
                            raise EmployeeAlreadyAssignedError()

                        assigned = Bed(
                            id=bed.id,
                            apartment_id=bed.apartment_id,
                            number=bed.number,
                            employee_uuid=user.id,
                            occupied_at=datetime.now(timezone.utc)
                        )
                        await tx.beds.save(assigned)
                        await tx.commit()
                        return assigned

            offset += page_size
            if offset >= page.total:
                raise NoAvailableBedsError()