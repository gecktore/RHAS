from datetime import datetime
from typing import Any, ClassVar, Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel, ConfigDict, model_validator

T = TypeVar("T")


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PatchModel(InputModel):
    nullable_fields: ClassVar[frozenset[str]] = frozenset()

    @model_validator(mode="after")
    def _forbid_null(self):
        for name in self.model_fields_set:
            if getattr(self, name) is None and name not in self.nullable_fields:
                raise ValueError(f"Поле {name} не может быть null")
        return self

    def changes(self) -> dict[str, Any]:
        return {name: getattr(self, name) for name in self.model_fields_set}


class OutputModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PageOut(OutputModel, Generic[T]):
    items: list[T]
    total: int
    limit: int
    offset: int


class BedOut(OutputModel):
    id: UUID
    apartment_id: UUID
    number: int
    employee_uuid: UUID | None = None
    occupied_at: datetime | None = None


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorOut(BaseModel):
    detail: ErrorDetail


def error_responses(*codes: int) -> dict[int | str, dict[str, Any]]:
    descriptions = {
        400: "Ошибка валидации",
        404: "Объект не найден",
        409: "Нарушено бизнес-правило",
        502: "Ошибка внешнего сервиса Platform",
    }
    return {code: {"model": ErrorOut, "description": descriptions[code]} for code in codes}
