from typing import Protocol, Self
from uuid import UUID
from types import TracebackType

from src.application.dto import AvailableApartmentItem
from src.domain.entities.apartment import Apartment
from src.domain.entities.bed import Bed
from src.domain.entities.building import Building
from src.domain.enums import Grade



class BuildingRepository(Protocol):
    async def add(self, building: Building) -> None: ...

    async def get(self, building_id: UUID) -> Building | None: ...

    async def get_for_update(self, building_id: UUID) -> Building | None: ...

    async def list_paginated(self, limit: int, offset: int) -> tuple[list[Building], int]: ...       
    
    async def update(self, building: Building) -> None: ...    
    
    async def delete(self, building_id: UUID) -> None: ...
    
    async def has_apartments(self, building_id: UUID) -> bool: ...

    async def has_occupied_beds(self, building_id: UUID) ->  bool: ...


class ApartmentRepository(Protocol):
    async def add_many(self, apartments: list[Apartment]) -> None: ...
    
    async def get(self, apartment_id: UUID) -> Apartment | None: ...
    
    async def search_available(
            self,
            building_id: UUID | None, 
            grade: Grade | None,
            limit: int,
            offset: int
            ) -> tuple[list[AvailableApartmentItem], int]: ...


class BedRepository(Protocol):
    async def add_many(self, beds: list[Bed]) -> None: ...

    async def get_for_update(self, bed_id: UUID) -> Bed | None: ...

    async def is_employee_assigned(self, employee_uuid: UUID) -> bool: ...

    async def save(self, bed: Bed) -> None: ...

class UnitOfWork(Protocol):
    buildings: BuildingRepository
    apartments: ApartmentRepository
    beds: BedRepository

    async def __aenter__(self) -> Self: ...

    async def __aexit__(
        self, 
        exc_type: type[BaseException] | None, 
        exc: BaseException | None, 
        tb: TracebackType | None
        ) -> None: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...