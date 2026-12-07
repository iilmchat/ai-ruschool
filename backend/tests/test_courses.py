"""Тесты каталога курсов: импорт 30 уроков, units/lessons count (S-05)."""

from collections.abc import AsyncIterator

import pytest
from httpx import AsyncClient

from tests.helpers import auth, register_teacher


async def test_catalog_lists_course_with_counts(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Каталог отдаёт курс математики 1 класса: 4 юнита, 30 уроков."""
    teacher = await register_teacher(client)
    response = await client.get(
        "/api/v1/courses?subject=math&grade=1&level=base",
        headers=auth(teacher["accessToken"]),
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["total"] == 1
    course = data["items"][0]
    assert course["subject"] == "math"
    assert course["grade"] == 1
    assert course["unitsCount"] == 4
    assert course["lessonsCount"] == 30
    assert course["title"] == "Математика, 1 класс"


async def test_course_detail_has_canonical_units(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Детали курса: юниты в каноническом порядке, 30 опубликованных уроков."""
    teacher = await register_teacher(client)
    headers = auth(teacher["accessToken"])
    listing = await client.get("/api/v1/courses", headers=headers)
    course_id = next(
        item["id"]
        for item in listing.json()["data"]["items"]
        if item["subject"] == "math" and item["grade"] == 1 and item["level"] == "base"
    )

    response = await client.get(f"/api/v1/courses/{course_id}", headers=headers)
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    slugs = [unit["slug"] for unit in data["units"]]
    assert slugs == [
        "numbers-1-10",
        "numbers-11-20",
        "addition-subtraction-20",
        "measurements",
    ]
    assert [unit["order"] for unit in data["units"]] == [1, 2, 3, 4]
    assert sum(len(unit["lessons"]) for unit in data["units"]) == 30
    assert data["units"][0]["lessons"][0]["slug"].startswith("math-g1-u1-l")


async def test_course_not_found_and_requires_auth(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Неизвестный курс — 404 not_found; без токена — 401 unauthorized."""
    teacher = await register_teacher(client)
    missing = await client.get(
        "/api/v1/courses/00000000-0000-0000-0000-000000000000",
        headers=auth(teacher["accessToken"]),
    )
    assert missing.status_code == 404
    assert missing.json()["data"] == {"code": "not_found"}

    anonymous = await client.get("/api/v1/courses")
    assert anonymous.status_code == 401
    assert anonymous.json()["data"] == {"code": "unauthorized"}


@pytest.mark.parametrize("grade", [0, 12])
async def test_course_grade_filter_validation(
    client: AsyncClient, catalog: AsyncIterator[None], grade: int
) -> None:
    """Некорректный grade — 422 validation_error."""
    teacher = await register_teacher(client)
    response = await client.get(
        f"/api/v1/courses?grade={grade}",
        headers=auth(teacher["accessToken"]),
    )
    assert response.status_code == 422
    assert response.json()["data"] == {"code": "validation_error"}
