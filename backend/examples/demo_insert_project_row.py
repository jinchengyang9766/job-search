import json
import sqlite3
from contextlib import closing

from backend.app.paths import PROJECT_ROOT
from backend.app.project import Project
from backend.app.project_history import build_creation_changes
from backend.app.project_store import _insert_project


def main() -> None:
    project = Project(
        name="Fictional reading tracker",
        project_type="personal",
        start_date="2026-01",
        is_ongoing=True,
        description="A fictional app for tracking books.",
        contributions=["Designed the reading list.", "Added a search feature."],
        tech_stack=["SQLite", "Python", "SQLite"],
    )
    schema = (PROJECT_ROOT / "backend" / "app" / "schema.sql").read_text(
        encoding="utf-8"
    )

    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema)

        try:
            _insert_project(connection, project, "invalid JSON")
        except sqlite3.IntegrityError as error:
            print("Expected history write failure:", error)
        else:
            raise AssertionError("Expected SQLite to reject the invalid history JSON.")

        counts = connection.execute(
            """
            SELECT (SELECT COUNT(*) FROM projects),
                   (SELECT COUNT(*) FROM project_contributions),
                   (SELECT COUNT(*) FROM project_technologies),
                   (SELECT COUNT(*) FROM project_history)
            """
        ).fetchone()
        print("Row counts after rollback (project, contributions, technologies, history):", counts)

        project_id = _insert_project(connection, project, build_creation_changes(project))

        row = connection.execute(
            """
            SELECT id, name, project_type, is_ongoing, created_at, updated_at
            FROM projects
            WHERE id = ?
            """,
            (project_id,),
        ).fetchone()

        print("Generated project ID:", project_id)
        print("Project row:", row)
        print("Contributions:", connection.execute(
            """
            SELECT position, contribution FROM project_contributions
            WHERE project_id = ? ORDER BY position
            """,
            (project_id,),
        ).fetchall())
        history = connection.execute(
            """
            SELECT project_id, operation, source_type, operated_at, changes
            FROM project_history
            WHERE project_id = ?
            """,
            (project_id,),
        ).fetchone()
        print("History event:", history[:4])
        print("History technology change:", json.loads(history[4])["tech_stack"])
        print("Technologies:", connection.execute(
            """
            SELECT position, technology FROM project_technologies
            WHERE project_id = ? ORDER BY position
            """,
            (project_id,),
        ).fetchall())


if __name__ == "__main__":
    main()
