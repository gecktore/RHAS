from uuid import UUID

from src.presentation.api.schemas.common import InputModel, OutputModel, PatchModel


class BuildingIn(InputModel):
    name: str
    address: str


class BuildingPatch(PatchModel):
    name: str | None = None
    address: str | None = None


class BuildingOut(OutputModel):
    id: UUID
    name: str
    address: str
    floors_count: int
