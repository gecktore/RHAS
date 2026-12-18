from uuid import UUID, uuid4

from src.application.dto import Page
from src.application.ports.storage import UnitOfWork
from src.domain.entities.apartment import Apartment
from src.domain.entities.bed import Bed
from src.domain.entities.building import Building
from src.domain.errors import (
    ApartmentsAlreadyGeneratedError,
    BuildingHasResidentsError,
    BuildingNotFoundError,
    ValidationError
)
from src.domain.services.housing import ApartmentGenerator, FloorGradeConfig


class CreateBuildingUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, name: str, address: str) -> Building:
        building = Building(
            id=uuid4(),
            name=name.strip(),
            address=address.strip()
        )
        async with self._uow as tx:
            await tx.buildings.add(building)
            await tx.commit()
        return building

class GetBuildingUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, building_id:UUID) -> Building:
        async with self._uow as tx:
            building = await tx.buildings.get(building_id)
            if building is None:
                raise BuildingNotFoundError()
            return building

class ListBuildingUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, limit: int = 20, offset: int = 0) -> Page[Building]:
        if limit <= 0 or limit > 100:
            raise ValidationError("Параметр limit должен быть в диапазоне от 1 до 100")
        if offset < 0:
            raise ValidationError("Параметр offset не может быть отрицательным")

        async with self._uow as tx:
            items, total = await tx.buildings.list_paginated(limit=limit, offset=offset)
            return Page(items=items, total=total, limit=limit, offset=offset)

class UpdateBuildingUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(
            self,
            building_id: UUID,
            name: str | None = None,
            address: str | None = None
    ) -> Building:
        async with self._uow as tx:
            building = await tx.buildings.get_for_update(building_id)
            if building is None:
                raise BuildingNotFoundError()

            updated = Building(
                id=building.id,
                name=building.name if name is None else name.strip(),
                address=building.address if address is None else address.strip(),
                floors_count=building.floors_count
            )
            await tx.buildings.update(updated)
            await tx.commit()
            return updated

class DeleteBuildingUseCase:
    def __init__(self, uow: UnitOfWork) -> None:
        self._uow = uow

    async def execute(self, building_id: UUID) -> None:
        async with self._uow as tx:
            building = await tx.buildings.get_for_update(building_id)
            if building is None:
                raise BuildingNotFoundError()
            if await tx.buildings.has_occupied_beds(building_id):
                raise BuildingHasResidentsError()

            await tx.buildings.delete(building_id)
            await tx.commit()

class GenerateApartmentUseCase:
    def __init__(self, uow: UnitOfWork, generator: ApartmentGenerator) -> None:
        self._uow = uow
        self._generator = generator

    async def execute(
            self,
            building_id: UUID,
            items: list[FloorGradeConfig]
    ) -> tuple[list[Apartment], list[Bed]]:
        async with self._uow as tx:
            building = await tx.buildings.get_for_update(building_id)
            if building is None:
                raise BuildingNotFoundError()
            if await tx.buildings.has_apartments(building_id):
                raise ApartmentsAlreadyGeneratedError()

            apartments, beds = self._generator.generate(building_id, items)
            await tx.apartments.add_many(apartments)
            await tx.beds.add_many(beds)
            await tx.commit()
            return apartments, beds