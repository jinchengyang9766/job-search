import json
from pprint import pprint

from backend.app.project import Project
from backend.app.project_history import build_creation_changes


def main() -> None:
    project = Project(
        name="Fictional reading tracker",
        project_type="personal",
        start_date="2026-01",
        is_ongoing=True,
        description="A fictional app for tracking books.",
        contributions=["Designed the reading list.", "Added a search feature."],
        tech_stack=["Python", "SQLite"],
    )
    changes_json = build_creation_changes(project)
    print(changes_json)
    print("\nDecoded changes:")
    pprint(json.loads(changes_json), sort_dicts=False)


if __name__ == "__main__":
    main()
