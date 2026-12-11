import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from pydantic import ValidationError

from backend.app.project import Project
from backend.app.project_history import list_project_history
from backend.app.project_store import (
    create_manual_project,
    get_project,
    update_manual_project,
)
from backend.tests.test_project import fictional_project_data


class ProjectUpdateTests(unittest.TestCase):
    def setUp(self) -> None:
        temporary_directory = self.enterContext(TemporaryDirectory())
        self.path = Path(temporary_directory) / "background.sqlite3"
        schema = Path(__file__).resolve().parents[1] / "app" / "schema.sql"
        with closing(sqlite3.connect(self.path)) as connection:
            connection.executescript(schema.read_text(encoding="utf-8"))
        self.data = fictional_project_data()
        self.project_id = create_manual_project(self.data, confirmed=True, database_path=self.path)
        self.before = get_project(self.project_id, database_path=self.path)
        self.history_before = list_project_history(self.project_id, database_path=self.path)
        self.updated = {
            **self.data,
            "description": "An updated description.",
            "contributions": ["Updated contribution."],
            "tech_stack": ["SQLite", "Python", "Python"],
        }

    def test_saves_project_and_history_once_when_retried(self) -> None:
        result = update_manual_project(
            self.project_id, self.updated, confirmed=True, database_path=self.path
        )
        self.assertIs(result, True)
        after = get_project(self.project_id, database_path=self.path)
        self.assertIsNotNone(after)
        self.assertEqual(after.project_id, self.project_id)
        self.assertEqual(after.created_at, self.before.created_at)
        self.assertNotEqual(after.updated_at, self.before.updated_at)
        self.assertEqual(
            after.model_dump(include=set(Project.model_fields)),
            Project.model_validate(self.updated).model_dump(),
        )
        history = list_project_history(self.project_id, database_path=self.path)
        self.assertEqual(history[:-1], self.history_before)
        self.assertEqual(history[-1]["operation"], "update")
        self.assertEqual(history[-1]["source_type"], "manual")
        self.assertEqual(history[-1]["operated_at"], after.updated_at)
        self.assertEqual(
            history[-1]["changes"],
            {
                field: {"before": self.data[field], "after": self.updated[field]}
                for field in ("description", "contributions", "tech_stack")
            },
        )

        retry = update_manual_project(
            self.project_id, self.updated, confirmed=True, database_path=self.path
        )
        self.assertIs(retry, False)
        self.assertEqual(get_project(self.project_id, database_path=self.path), after)
        self.assertEqual(list_project_history(self.project_id, database_path=self.path), history)

    def test_missing_project_does_not_create_content_or_history(self) -> None:
        missing_id = self.project_id + 1
        result = update_manual_project(
            missing_id, self.updated, confirmed=True, database_path=self.path
        )
        self.assertIsNone(result)
        self.assertIsNone(get_project(missing_id, database_path=self.path))
        self.assertEqual(list_project_history(missing_id, database_path=self.path), [])

    def test_unconfirmed_or_invalid_update_preserves_data(self) -> None:
        with self.assertRaisesRegex(ValueError, "requires explicit confirmation"):
            update_manual_project(
                self.project_id, self.updated, confirmed=False, database_path=self.path
            )
        with self.assertRaises(ValidationError):
            update_manual_project(
                self.project_id, {**self.updated, "tech_stack": []},
                confirmed=True, database_path=self.path,
            )
        self.assert_original_data()

    def test_history_failure_rolls_back_project_and_both_child_lists(self) -> None:
        with closing(sqlite3.connect(self.path)) as connection:
            connection.executescript(
                """
                CREATE TRIGGER reject_update_history
                BEFORE INSERT ON project_history
                WHEN NEW.operation = 'update'
                BEGIN
                    SELECT RAISE(ABORT, 'forced history failure');
                END;
                """
            )

        with self.assertRaisesRegex(sqlite3.IntegrityError, "forced history failure"):
            update_manual_project(
                self.project_id, self.updated, confirmed=True, database_path=self.path
            )
        self.assert_original_data()

    def assert_original_data(self) -> None:
        self.assertEqual(get_project(self.project_id, database_path=self.path), self.before)
        self.assertEqual(
            list_project_history(self.project_id, database_path=self.path), self.history_before
        )
