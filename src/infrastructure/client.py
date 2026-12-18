from typing import Any
from uuid import UUID

import httpx

from src.domain.entities.specialization import Specialization
from src.domain.entities.user import User
from src.domain.enums import Department, Grade
from src.domain.errors import (
    EmployeeNotFoundError,
    ExternalServiceError,
    ValidationError,
)


def _parse_specialization(raw: dict[str, Any] | None) -> Specialization | None:
    if raw is None:
        return None
    return Specialization(
        id=int(raw["id"]),
        name=str(raw["name"]),
    )


def _parse_user(raw: dict[str, Any]) -> User:
    raw_grade = raw.get("grade")
    return User(
        id=UUID(raw["uuid"]),
        hrp_uuid=UUID(raw["hrp_uuid"]),
        max_id=int(raw["max_id"]),
        chat_id=int(raw["chat_id"]),
        first_name=str(raw["first_name"]),
        last_name=str(raw["last_name"]),
        patronymic=str(raw["patronymic"]),
        is_student=bool(raw["is_student"]),
        age=int(raw["age"]),
        specialization=_parse_specialization(raw.get("specialization")),
        department=Department(raw["department"]),
        grade=None if raw_grade is None else Grade(raw_grade),
        course=raw["course"],
    )


class HttpPlatformClient:
    def __init__(self, http_client: httpx.AsyncClient) -> None:
        self._http = http_client

    async def get_user(self, user_uuid: UUID) -> User:
        response = await self._request(f"/users/{user_uuid}")
        if response.status_code == 404:
            raise EmployeeNotFoundError()
        if response.status_code == 422:
            raise ValidationError("Неверный формат UUID пользователя")
        if response.status_code != 200:
            raise ExternalServiceError()
        return _parse_user(response.json())

    async def search_users(self, search: str | None = None) -> list[User]:
        params = {"search": search} if search and search.strip() else None
        response = await self._request("/users", params=params)
        if response.status_code != 200:
            raise ExternalServiceError()
        return [_parse_user(item) for item in response.json()]

    async def get_specializations(self) -> list[Specialization]:
        response = await self._request("/specializations")
        if response.status_code != 200:
            raise ExternalServiceError()
        return [
            Specialization(id=int(item["id"]), name=str(item["name"]))
            for item in response.json()
        ]

    async def _request(
        self,
        path: str,
        params: dict[str, str] | None = None,
    ) -> httpx.Response:
        try:
            response = await self._http.get(path, params=params)
        except httpx.HTTPError as exc:
            raise ExternalServiceError(
                "Не удалось связаться с внешним сервисом Platform"
            ) from exc

        if response.status_code == 401:
            raise ExternalServiceError(
                "Ошибка авторизации во внешнем сервисе Platform"
            )
        return response