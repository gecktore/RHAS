from uuid import UUID

from sqlalchemy import Integer, cast, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.application.dto import AvailableApartmentItem
from src.domain.entities.apartment import Apartment
from src.domain.entities.bed import Bed
from src.domain.enums import Grade
from src.infrastructure.db.mappers import (
    apartment_to_entity,
    apartment_to_model,
    bed_to_entity,
)
from src.infrastructure.db.models import ApartmentModel, BedModel, BuildingModel


class SqlAlchemyApartmentRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_many(self, apartments: list[Apartment]) -> None:
        self._session.add_all([apartment_to_model(apt) for apt in apartments])

    async def get(self, apartment_id: UUID) -> Apartment | None:
        row = await self._session.get(ApartmentModel, apartment_id)
        return None if row is None else apartment_to_entity(row)

    async def search_available(
        self,
        building_id: UUID | None,
        grade: Grade | None,
        limit: int,
        offset: int,
    ) -> tuple[list[AvailableApartmentItem], int]:
        has_free_bed = exists().where(
            BedModel.apartment_id == ApartmentModel.id,
            BedModel.employee_uuid.is_(None),
        )
        filters = [has_free_bed]
        if building_id is not None:
            filters.append(ApartmentModel.building_id == building_id)
        if grade is not None:
            filters.append(ApartmentModel.grade == grade)
            filters.append(ApartmentModel.capacity == grade.capacity)
            filters.append(ApartmentModel.floor.in_(tuple(grade.allowed_floor)))

        count_stmt = (
            select(func.count())
            .select_from(ApartmentModel)
            .where(*filters)
        )
        total = int(await self._session.scalar(count_stmt) or 0)
        if total == 0:
            return [], 0

        stmt = (
            select(ApartmentModel, BuildingModel.name, BuildingModel.address)
            .join(BuildingModel, BuildingModel.id == ApartmentModel.building_id)
            .where(*filters)
            .order_by(
                ApartmentModel.building_id,
                ApartmentModel.floor,
                cast(ApartmentModel.number, Integer),
                ApartmentModel.id,
            )
            .limit(limit)
            .offset(offset)
        )
        rows = (await self._session.execute(stmt)).all()
        apartment_ids = [apt.id for apt, _, _ in rows]

        free_beds_stmt = (
            select(BedModel)
            .where(
                BedModel.apartment_id.in_(apartment_ids),
                BedModel.employee_uuid.is_(None),
            )
            .order_by(BedModel.number)
        )
        beds_by_apartment: dict[UUID, list[Bed]] = {aid: [] for aid in apartment_ids}
        for bed_row in (await self._session.execute(free_beds_stmt)).scalars().all():
            beds_by_apartment[bed_row.apartment_id].append(bed_to_entity(bed_row))

        items = [
            AvailableApartmentItem(
                apartment_id=apt.id,
                building_id=apt.building_id,
                building_name=b_name,
                address=b_address,
                number=apt.number,
                floor=apt.floor,
                grade=Grade(apt.grade),
                capacity=apt.capacity,
                free_beds=beds_by_apartment[apt.id],
            )
            for apt, b_name, b_address in rows
        ]
        return items, total
