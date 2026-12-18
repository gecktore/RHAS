from collections.abc import AsyncIterator

import httpx
from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from src.application.ports.platform import PlatformClient
from src.application.ports.storage import UnitOfWork
from src.application.use_cases.assigments import (
    AssignAutomaticallyUseCase,
    AssignManuallyUseCase,
    SearchAvailableApartmentUseCase,
)
from src.application.use_cases.building import (
    CreateBuildingUseCase,
    DeleteBuildingUseCase,
    GenerateApartmentUseCase,
    GetBuildingUseCase,
    ListBuildingUseCase,
    UpdateBuildingUseCase,
)
from src.config import Settings
from src.domain.services.housing import ApartmentGenerator, AssigmentPolicy
from src.infrastructure.db.session import create_db_engine, create_session_factory
from src.infrastructure.client import HttpPlatformClient
from src.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class AppProvider(Provider):
    @provide(scope=Scope.APP)
    def settings(self) -> Settings:
        return Settings.from_env()

    @provide(scope=Scope.APP)
    async def engine(self, settings: Settings) -> AsyncIterator[AsyncEngine]:
        engine = create_db_engine(settings.database_url)
        try:
            yield engine
        finally:
            await engine.dispose()

    @provide(scope=Scope.APP)
    def session_factory(
        self, engine: AsyncEngine
    ) -> async_sessionmaker[AsyncSession]:
        return create_session_factory(engine)

    @provide(scope=Scope.APP)
    async def http_client(
        self, settings: Settings
    ) -> AsyncIterator[httpx.AsyncClient]:
        async with httpx.AsyncClient(
            base_url=settings.platform_base_url,
            headers={
                "X-API-KEY": settings.platform_api_key,
                "Accept": "application/json",
            },
            timeout=10.0,
        ) as client:
            yield client

    @provide(scope=Scope.APP)
    def platform_client(self, http_client: httpx.AsyncClient) -> PlatformClient:
        return HttpPlatformClient(http_client)

    @provide(scope=Scope.APP)
    def apartment_generator(self) -> ApartmentGenerator:
        return ApartmentGenerator()

    @provide(scope=Scope.APP)
    def assignment_policy(self) -> AssigmentPolicy:
        return AssigmentPolicy()

    @provide(scope=Scope.REQUEST)
    def uow(
        self, session_factory: async_sessionmaker[AsyncSession]
    ) -> UnitOfWork:
        return SqlAlchemyUnitOfWork(session_factory)

    create_building = provide(CreateBuildingUseCase, scope=Scope.REQUEST)
    get_building = provide(GetBuildingUseCase, scope=Scope.REQUEST)
    list_buildings = provide(ListBuildingUseCase, scope=Scope.REQUEST)
    update_building = provide(UpdateBuildingUseCase, scope=Scope.REQUEST)
    delete_building = provide(DeleteBuildingUseCase, scope=Scope.REQUEST)
    generate_apartments = provide(GenerateApartmentUseCase, scope=Scope.REQUEST)
    search_apartments = provide(SearchAvailableApartmentUseCase, scope=Scope.REQUEST)
    assign_manually = provide(AssignManuallyUseCase, scope=Scope.REQUEST)
    assign_automatically = provide(AssignAutomaticallyUseCase, scope=Scope.REQUEST)
