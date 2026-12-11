import unittest

from backend.app.project import Project
from backend.app.project_history import build_update_changes
from backend.app.project_store import StoredProject
from backend.tests.test_project import fictional_project_data


class UpdateChangesTests(unittest.TestCase):
    def test_records_only_the_changed_description(self):
        data = fictional_project_data()
        before = Project.model_validate(data)
        after = Project.model_validate({**data, "description": "An updated description."})

        self.assertEqual(
            build_update_changes(before, after),
            {
                "description": {
                    "before": before.description,
                    "after": after.description,
                },
            },
        )

    def test_identical_content_ignores_storage_metadata(self):
        data = fictional_project_data()
        before = StoredProject(
            **data,
            project_id=1,
            created_at="2026-12-11T15:00:00+00:00",
            updated_at="2026-12-11T15:00:00+00:00",
        )
        after = Project.model_validate(data)

        self.assertEqual(build_update_changes(before, after), {})

    def test_records_a_technology_reorder(self):
        data = {**fictional_project_data(), "tech_stack": ["Python", "SQLite", "Python"]}
        before = Project.model_validate(data)
        after = Project.model_validate({**data, "tech_stack": ["SQLite", "Python", "Python"]})

        self.assertEqual(
            build_update_changes(before, after),
            {"tech_stack": {"before": before.tech_stack, "after": after.tech_stack}},
        )
