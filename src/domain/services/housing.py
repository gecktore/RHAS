from dataclasses import dataclass
from uuid import UUID, uuid4

from src.domain.entities.apartment import Apartment
from src.domain.entities.bed import Bed
from src.domain.entities.user import User
from src.domain.enums import Grade
from src.domain.errors import (
    BedAlreadyOccupiedError,
    GradeMismatchError,
    InvalidGenerationCongfigError,
    StudentPermissiontError
)


@dataclass
class FloorGradeConfig:
    floor: int
    grade: Grade
    apartments_count: int


class ApartmentGenerator:
    def generate(
            self,
            building_id: UUID,
            items: list[FloorGradeConfig]
    ) -> tuple[list[Apartment], list[Bed]]:
        if not items:
            raise InvalidGenerationCongfigError("Конфигурация генерации не может быть пустой")

        seen: set[tuple[int, Grade]] = set()
        for item in items:
            if isinstance(item.apartments_count, bool) or item.apartments_count <= 0:
                raise InvalidGenerationCongfigError(
                    "Количество квартир должно быть положительным целым числом"
                )
            if item.floor not in item.grade.allowed_floor:
                raise InvalidGenerationCongfigError(
                    f"Этаж {item.floor} недопустим для грейда {item.grade}"
                )
            pair = (item.floor, item.grade)
            if pair in seen:
                raise InvalidGenerationCongfigError(
                    f"Повторяющаяся запись для этажа {item.floor} и грейда {item.grade}"
                )
            seen.add(pair)

        apartments: list[Apartment] = []
        beds: list[Bed] = []
        apartment_number = 1

        ordered_items = sorted(items, key=lambda x:(x.floor, x.grade.value))
        for item in ordered_items:
            capacity = item.grade.capacity
            for _ in range(item.apartments_count):
                apartment = Apartment(
                    id=uuid4(),
                    building_id=building_id,
                    number=str(apartment_number),
                    floor=item.floor,
                    grade=item.grade,
                    capacity=capacity
                )
                apartments.append(apartment)
                apartment_number += 1

                for bed_number in range(1, capacity+1):
                    beds.append(
                        Bed(
                            id=uuid4(),
                            apartment_id=apartment.id,
                            number=bed_number
                        )
                    )
        return apartments, beds


class AssigmentPolicy:
    def validate(self, user: User, apartment: Apartment, bed: Bed) ->  None:
        if user.is_student:
            raise StudentPermissiontError()
        if user.grade is None:
            raise GradeMismatchError("У сотрудника не указан грейд")
        if apartment.grade != user.grade:
            raise GradeMismatchError("Грейд квартиры не соответсвует грейду сотрудника")
        if apartment.floor not in user.grade.allowed_floor:
            raise GradeMismatchError("Этаж квартиры недопустим для грейда сотрудника")
        if apartment.capacity != user.grade.capacity:
            raise GradeMismatchError("Вместимость квартиры не соответствует грейду сотрудника")
        if not bed.is_free:
            raise BedAlreadyOccupiedError()