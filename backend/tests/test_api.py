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
