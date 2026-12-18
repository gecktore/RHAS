from typing import Protocol
from uuid import UUID

from src.domain.entities.specialization import Specialization
from src.domain.entities.user import User


class PlatformClient(Protocol):
    async def get_user(self, user_uuid: UUID) -> User: ...
    
    async def search_users(self, search: str | None = None) -> list[User]: ...

    async def get_specializations(self) -> list[Specialization]: ...