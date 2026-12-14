import json
import sqlite3
import unittest
from contextlib import closing
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
from unittest.mock import patch

from httpx import ASGITransport, AsyncClient

from backend.app.main import app
from backend.tests.test_project import fictional_project_data


class ApiTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        directory = TemporaryDirectory(prefix="job-search-api-")
        resolved = Path(directory.name).resolve()
        self.assertEqual(resolved.parent, Path(gettempdir()).resolve())
        self.addCleanup(directory.cleanup)
        self.database_path = resolved / "background.sqlite3"
        schema_path = Path(__file__).resolve().parents[1] / "app" / "schema.sql"
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.executescript(schema_path.read_text(encoding="utf-8"))

        database_patch = patch("backend.app.main.BACKGROUND_DATABASE_PATH", self.database_path)
        database_patch.start()
        self.addCleanup(database_patch.stop)
        self.client = AsyncClient(transport=ASGITransport(app=app), base_url="http://test")
        self.addAsyncCleanup(self.client.aclose)

    def assert_database_empty(self) -> None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            counts = connection.execute(
                """
                SELECT (SELECT COUNT(*) FROM projects),
                       (SELECT COUNT(*) FROM project_contributions),
                       (SELECT COUNT(*) FROM project_technologies),
                       (SELECT COUNT(*) FROM project_history)
                """
            ).fetchone()
        self.assertEqual(counts, (0, 0, 0, 0))

    async def test_health(self) -> None:
        response = await self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    async def test_read_project_by_id_returns_fields_and_ordered_lists(self) -> None:
        first = await self.client.post(
            "/projects", json={"confirmed": True, "project": fictional_project_data()}
        )
        self.assertEqual(first.status_code, 201, first.text)

        project = {
            **fictional_project_data(),
            "name": "Fictional project with ordered lists",
            "is_ongoing": False,
            "end_date": "2026-02",
            "contributions": ["Second alphabetically", "First alphabetically", "Second alphabetically"],
            "tech_stack": ["SQLite", "Python", "SQLite"],
        }
        created = await self.client.post("/projects", json={"confirmed": True, "project": project})
        self.assertEqual(created.status_code, 201, created.text)
        project_id = created.json()["project_id"]
        self.assertNotEqual(project_id, first.json()["project_id"])

        response = await self.client.get(f"/projects/{project_id}")
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(payload.pop("project_id"), project_id)
        created_at = payload.pop("created_at")
        self.assertIsNotNone(datetime.fromisoformat(created_at).utcoffset())
        self.assertEqual(payload.pop("updated_at"), created_at)
        self.assertIs(payload["is_ongoing"], False)
        self.assertEqual(payload, {**project, "organization": None})

    async def test_read_project_with_unknown_id_returns_not_found(self) -> None:
        response = await self.client.get("/projects/123")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Project not found."})

    async def test_list_projects_returns_empty_array_for_empty_database(self) -> None:
        response = await self.client.get("/projects")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    async def test_list_projects_keeps_each_projects_ordered_lists(self) -> None:
        first = {
            **fictional_project_data(),
            "name": "Z project",
            "contributions": ["Second", "First", "Second"],
            "tech_stack": ["SQLite", "Python", "SQLite"],
        }
        second = {
            **fictional_project_data(),
            "name": "A project",
            "contributions": ["Separate contribution"],
            "tech_stack": ["FastAPI"],
        }
        expected = []
        for project in (first, second):
            created = await self.client.post(
                "/projects", json={"confirmed": True, "project": project}
            )
            self.assertEqual(created.status_code, 201, created.text)
            project_id = created.json()["project_id"]
            detail = await self.client.get(f"/projects/{project_id}")
            self.assertEqual(detail.status_code, 200, detail.text)
            expected.append(detail.json())

        response = await self.client.get("/projects")
        self.assertEqual(response.status_code, 200, response.text)
        projects = response.json()
        self.assertEqual(projects, expected)
        self.assertEqual([project["name"] for project in projects], ["Z project", "A project"])
        self.assertEqual(projects[0]["contributions"], first["contributions"])
        self.assertEqual(projects[0]["tech_stack"], first["tech_stack"])
        self.assertEqual(projects[1]["contributions"], second["contributions"])
        self.assertEqual(projects[1]["tech_stack"], second["tech_stack"])

    async def test_confirmed_project_is_saved_with_creation_history(self) -> None:
        project = fictional_project_data()
        response = await self.client.post("/projects", json={"confirmed": True, "project": project})
        self.assertEqual(response.status_code, 201, response.text)
        self.assertEqual(response.json(), {"project_id": 1})

        with closing(sqlite3.connect(self.database_path)) as connection:
            projects = connection.execute("SELECT id, name FROM projects").fetchall()
            events = connection.execute(
                "SELECT project_id, operation, source_type, changes FROM project_history"
            ).fetchall()
        self.assertEqual(projects, [(1, project["name"])])
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0][:3], (1, "create", "manual"))
        self.assertEqual(
            json.loads(events[0][3])["name"], {"before": None, "after": project["name"]}
        )

    async def test_rejected_requests_leave_all_tables_empty(self) -> None:
        project = fictional_project_data()
        rejected = (
            ("unconfirmed", {"confirmed": False, "project": project}),
            ("confirmation omitted", {"project": project}),
            ("coerced confirmation", {"confirmed": 1, "project": project}),
            ("invalid project", {"confirmed": True, "project": {**project, "name": ""}}),
        )
        for label, payload in rejected:
            with self.subTest(label=label):
                response = await self.client.post("/projects", json=payload)
                self.assertEqual(response.status_code, 422)
                self.assert_database_empty()

    async def test_history_write_failure_returns_error_and_rolls_back(self) -> None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.executescript(
                """
                CREATE TRIGGER fail_history BEFORE INSERT ON project_history
                BEGIN
                    SELECT RAISE(ABORT, 'forced history failure');
                END;
                """
            )
        response = await self.client.post(
            "/projects", json={"confirmed": True, "project": fictional_project_data()}
        )
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {"detail": "Unable to save the project."})
        self.assert_database_empty()

    async def test_update_reports_change_and_identical_retry(self) -> None:
        project = fictional_project_data()
        created = await self.client.post("/projects", json={"confirmed": True, "project": project})
        self.assertEqual(created.status_code, 201, created.text)
        project_id = created.json()["project_id"]
        url = f"/projects/{project_id}"
        updated_project = {**project, "description": "Updated through the API."}
        payload = {"confirmed": True, "project": updated_project}

        response = await self.client.put(url, json=payload)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {"project_id": project_id, "changed": True})
        stored = await self.client.get(url)
        self.assertEqual(stored.status_code, 200)
        self.assertEqual(stored.json()["description"], updated_project["description"])

        retry = await self.client.put(url, json=payload)
        self.assertEqual(retry.status_code, 200, retry.text)
        self.assertEqual(retry.json(), {"project_id": project_id, "changed": False})

    async def test_update_maps_missing_project_and_rejects_invalid_requests(self) -> None:
        project = fictional_project_data()
        valid_payload = {"confirmed": True, "project": project}
        response = await self.client.put("/projects/123", json=valid_payload)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Project not found."})

        cases = (
            ("/projects/123", {"confirmed": False, "project": project}),
            ("/projects/123", {"confirmed": 1, "project": project}),
            ("/projects/123", {"confirmed": True, "project": {"description": "Partial input"}}),
            (f"/projects/{2**63}", valid_payload),
        )
        for url, payload in cases:
            with self.subTest(url=url, payload=payload):
                response = await self.client.put(url, json=payload)
                self.assertEqual(response.status_code, 422, response.text)
        self.assert_database_empty()

    async def test_update_history_failure_returns_error_and_preserves_project(self) -> None:
        project = fictional_project_data()
        created = await self.client.post("/projects", json={"confirmed": True, "project": project})
        self.assertEqual(created.status_code, 201, created.text)
        url = f"/projects/{created.json()['project_id']}"
        before = await self.client.get(url)
        self.assertEqual(before.status_code, 200)
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.executescript(
                """
                CREATE TRIGGER fail_update_history BEFORE INSERT ON project_history
                WHEN NEW.operation = 'update'
                BEGIN
                    SELECT RAISE(ABORT, 'forced history failure');
                END;
                """
            )

        response = await self.client.put(
            url,
            json={"confirmed": True, "project": {**project, "description": "Failed update."}},
        )
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json(), {"detail": "Unable to update the project."})
        after = await self.client.get(url)
        self.assertEqual(after.status_code, 200)
        self.assertEqual(after.json(), before.json())

    async def test_delete_returns_no_content_then_not_found(self) -> None:
        created = await self.client.post(
            "/projects", json={"confirmed": True, "project": fictional_project_data()}
        )
        self.assertEqual(created.status_code, 201, created.text)
        url = f"/projects/{created.json()['project_id']}"

        response = await self.client.delete(url, params={"confirmed": "true"})
        self.assertEqual(response.status_code, 204, response.text)
        self.assertEqual(response.content, b"")
        self.assertEqual((await self.client.get(url)).status_code, 404)
        listing = await self.client.get("/projects")
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(listing.json(), [])

        retry = await self.client.delete(url, params={"confirmed": "true"})
        self.assertEqual(retry.status_code, 404)
        self.assertEqual(retry.json(), {"detail": "Project not found."})

    async def test_delete_rejects_requests_without_explicit_confirmation(self) -> None:
        created = await self.client.post(
            "/projects", json={"confirmed": True, "project": fictional_project_data()}
        )
        self.assertEqual(created.status_code, 201, created.text)
        url = f"/projects/{created.json()['project_id']}"

        for params in ({}, {"confirmed": "false"}, {"confirmed": "1"}):
            with self.subTest(params=params):
                response = await self.client.delete(url, params=params)
                self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual((await self.client.get(url)).status_code, 200)
