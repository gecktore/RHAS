from uuid import UUID

from sqlalchemy import exists, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.entities.bed import Bed
from src.domain.errors import EmployeeAlreadyAssignedError
from src.infrastructure.db.mappers import bed_to_entity, bed_to_model
from src.infrastructure.db.models import BedModel


class SqlAlchemyBedRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_many(self, beds: list[Bed]) -> None:
        self._session.add_all([bed_to_model(bed) for bed in beds])

    async def get_for_update(self, bed_id: UUID) -> Bed | None:
        stmt = select(BedModel).where(BedModel.id == bed_id).with_for_update()
        row = (await self._session.execute(stmt)).scalar_one_or_none()
        return None if row is None else bed_to_entity(row)

    async def is_employee_assigned(self, employee_uuid: UUID) -> bool:
        stmt = select(exists().where(BedModel.employee_uuid == employee_uuid))
        return bool(await self._session.scalar(stmt))

    async def save(self, bed: Bed) -> None:
        row = await self._session.get(BedModel, bed.id)
        if row is None:
            return
        bed_to_model(bed, row)
        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise EmployeeAlreadyAssignedError() from exc
