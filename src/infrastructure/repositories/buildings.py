from uuid import UUID

from sqlalchemy import delete, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.building import Building
from src.infrastructure.db.mappers import building_to_entity, building_to_model
from src.infrastructure.db.models import ApartmentModel, BedModel, BuildingModel


class SqlAlchemyBuildingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, building: Building) -> None:
        self._session.add(building_to_model(building))

    async def get(self, building_id: UUID) -> Building | None:
        row = await self._session.get(BuildingModel, building_id)
        return None if row is None else building_to_entity(row)

    async def get_for_update(self, building_id: UUID) -> Building | None:
        stmt = (
            select(BuildingModel)
            .where(BuildingModel.id == building_id)
            .with_for_update()
        )
        row = (await self._session.execute(stmt)).scalar_one_or_none()
        return None if row is None else building_to_entity(row)

    async def list_paginated(
        self, limit: int, offset: int
    ) -> tuple[list[Building], int]:
        total = await self._session.scalar(
            select(func.count()).select_from(BuildingModel)
        )
        stmt = (
            select(BuildingModel)
            .order_by(BuildingModel.name, BuildingModel.id)
            .limit(limit)
            .offset(offset)
        )
        rows = (await self._session.execute(stmt)).scalars().all()
        return [building_to_entity(row) for row in rows], int(total or 0)

    async def update(self, building: Building) -> None:
        row = await self._session.get(BuildingModel, building.id)
        if row is not None:
            building_to_model(building, row)

    async def delete(self, building_id: UUID) -> None:
        await self._session.execute(
            delete(BuildingModel).where(BuildingModel.id == building_id)
        )

    async def has_apartments(self, building_id: UUID) -> bool:
        stmt = select(exists().where(ApartmentModel.building_id == building_id))
        return bool(await self._session.scalar(stmt))

    async def has_occupied_beds(self, building_id: UUID) -> bool:
        stmt = select(
            exists().where(
                BedModel.apartment_id == ApartmentModel.id,
                ApartmentModel.building_id == building_id,
                BedModel.employee_uuid.is_not(None),
            )
        )
        return bool(await self._session.scalar(stmt))
