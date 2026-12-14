import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from backend.app.project import Project
from backend.app.project_history import list_project_history
from backend.app.project_store import (
    create_manual_project,
    delete_manual_project,
    get_project,
    list_projects,
    update_manual_project,
)
from backend.tests.test_project import fictional_project_data


class ProjectDeleteTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = self.enterContext(TemporaryDirectory())
        self.path = Path(directory) / "background.sqlite3"
        schema = Path(__file__).resolve().parents[1] / "app" / "schema.sql"
        with closing(sqlite3.connect(self.path)) as connection:
            connection.executescript(schema.read_text(encoding="utf-8"))
        self.data = fictional_project_data()
        self.project_id = create_manual_project(
            self.data, confirmed=True, database_path=self.path
        )

    def test_deletes_only_target_and_retains_its_history(self) -> None:
        other_id = create_manual_project(
            {**self.data, "name": "Another fictional project"},
            confirmed=True,
            database_path=self.path,
        )
        other_before = get_project(other_id, database_path=self.path)
        updated = {
            **self.data,
            "description": "Final description.",
            "tech_stack": ["SQLite", "Python", "SQLite"],
        }
        self.assertTrue(
            update_manual_project(
                self.project_id, updated, confirmed=True, database_path=self.path
            )
        )
        prior_history = list_project_history(self.project_id, database_path=self.path)

        self.assertTrue(
            delete_manual_project(self.project_id, confirmed=True, database_path=self.path)
        )
        self.assertIsNone(get_project(self.project_id, database_path=self.path))
        self.assertEqual(list_projects(database_path=self.path), [other_before])
        with closing(sqlite3.connect(self.path)) as connection:
            self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])
        history = list_project_history(self.project_id, database_path=self.path)
        self.assertEqual(history[:-1], prior_history)
        self.assertEqual(history[-1]["operation"], "delete")
        self.assertEqual(history[-1]["source_type"], "manual")
        self.assertEqual(
            history[-1]["changes"],
            {
                field: {"before": value, "after": None}
                for field, value in Project.model_validate(updated).model_dump(mode="json").items()
            },
        )

        self.assertFalse(
            delete_manual_project(self.project_id, confirmed=True, database_path=self.path)
        )
        self.assertEqual(list_project_history(self.project_id, database_path=self.path), history)

    def test_unconfirmed_deletion_preserves_project_and_history(self) -> None:
        before = get_project(self.project_id, database_path=self.path)
        history = list_project_history(self.project_id, database_path=self.path)

        with self.assertRaisesRegex(ValueError, "requires explicit confirmation"):
            delete_manual_project(self.project_id, confirmed=False, database_path=self.path)

        self.assertEqual(get_project(self.project_id, database_path=self.path), before)
        self.assertEqual(list_project_history(self.project_id, database_path=self.path), history)

    def test_history_failure_rolls_back_deletion(self) -> None:
        before = get_project(self.project_id, database_path=self.path)
        history = list_project_history(self.project_id, database_path=self.path)
        with closing(sqlite3.connect(self.path)) as connection:
            connection.executescript(
                """
                CREATE TRIGGER reject_delete_history
                BEFORE INSERT ON project_history
                WHEN NEW.operation = 'delete'
                BEGIN
                    SELECT RAISE(ABORT, 'forced history failure');
                END;
                """
            )

        with self.assertRaisesRegex(sqlite3.IntegrityError, "forced history failure"):
            delete_manual_project(self.project_id, confirmed=True, database_path=self.path)

        self.assertEqual(get_project(self.project_id, database_path=self.path), before)
        self.assertEqual(list_project_history(self.project_id, database_path=self.path), history)
