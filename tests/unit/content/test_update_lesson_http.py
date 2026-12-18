"""HTTP-layer test for PATCH /admin/lessons/{id} with description null vs omitted."""
import dataclasses
from uuid import uuid4

from fastapi.testclient import TestClient

from app.api.config.dependencies.auth_deps import get_current_user, require_admin
from app.api.controllers.content_module.content_routes.content_router import get_update_lesson
from app.domain.auth_module.auth_model import User
from app.main import app
from app.services.content_module.lessons.crud_admin import UpdateLesson
from tests.unit.content.test_lessons_use_cases import (
    FakeDriveChecker,
    FakeLessonRepo,
    FakeModuleRepo,
    _make_lesson,
)


def test_patch_description_null_clears_and_omitted_keeps() -> None:
    admin = User(id=uuid4(), email="admin@test.com", role="admin", inactive=False)
    lesson = dataclasses.replace(_make_lesson(), description="Antiga")
    repo = FakeLessonRepo([lesson])
    use_case = UpdateLesson(repo, FakeModuleRepo(), FakeDriveChecker())

    app.dependency_overrides[get_current_user] = lambda: admin
    app.dependency_overrides[require_admin] = lambda: admin
    app.dependency_overrides[get_update_lesson] = lambda: use_case
    try:
        client = TestClient(app, raise_server_exceptions=False)
        url = f"/api/v1/admin/lessons/{lesson.id}"

        omitted = client.patch(url, json={"title": "Novo"})
        assert omitted.status_code == 200
        assert omitted.json()["description"] == "Antiga"

        cleared = client.patch(url, json={"description": None})
        assert cleared.status_code == 200
        assert cleared.json()["description"] is None
    finally:
        app.dependency_overrides.clear()


def test_patch_duration_null_clears_and_omitted_keeps() -> None:
    admin = User(id=uuid4(), email="admin@test.com", role="admin", inactive=False)
    lesson = dataclasses.replace(_make_lesson(), duration_minutes=30)
    repo = FakeLessonRepo([lesson])
    use_case = UpdateLesson(repo, FakeModuleRepo(), FakeDriveChecker())

    app.dependency_overrides[get_current_user] = lambda: admin
    app.dependency_overrides[require_admin] = lambda: admin
    app.dependency_overrides[get_update_lesson] = lambda: use_case
    try:
        client = TestClient(app, raise_server_exceptions=False)
        url = f"/api/v1/admin/lessons/{lesson.id}"

        omitted = client.patch(url, json={"title": "Novo"})
        assert omitted.status_code == 200
        assert omitted.json()["duration_minutes"] == 30

        cleared = client.patch(url, json={"duration_minutes": None})
        assert cleared.status_code == 200
        assert cleared.json()["duration_minutes"] is None
    finally:
        app.dependency_overrides.clear()
