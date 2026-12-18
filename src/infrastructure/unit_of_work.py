from types import TracebackType
from typing import Self

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.infrastructure.repositories.apartments import SqlAlchemyApartmentRepository
from src.infrastructure.repositories.beds import SqlAlchemyBedRepository
from src.infrastructure.repositories.buildings   import SqlAlchemyBuildingRepository


class SqlAlchemyUnitOfWork:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession]) -> None:
        self._session_factory = session_factory
        self._session: AsyncSession | None = None
        self.buildings: SqlAlchemyBuildingRepository
        self.apartments: SqlAlchemyApartmentRepository
        self.beds: SqlAlchemyBedRepository

    async def __aenter__(self) -> Self:
        self._session = self._session_factory()
        self.buildings = SqlAlchemyBuildingRepository(self._session)
        self.apartments = SqlAlchemyApartmentRepository(self._session)
        self.beds = SqlAlchemyBedRepository(self._session)
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        if self._session is None:
            return
        try:
            if exc_type is not None:
                await self._session.rollback()
        finally:
            await self._session.close()
            self._session = None

    async def commit(self) -> None:
        if self._session is not None:
            await self._session.commit()

    async def rollback(self) -> None:
        if self._session is not None:
            await self._session.rollback()
