import sqlite3
from contextlib import closing
from datetime import UTC, datetime

from backend.app.paths import PROJECT_ROOT
from backend.app.project import Project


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
    timestamp = datetime.now(UTC).isoformat(timespec="seconds")
    schema = (PROJECT_ROOT / "backend" / "app" / "schema.sql").read_text(
        encoding="utf-8"
    )

    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(schema)
        cursor = connection.execute(
            """
            INSERT INTO projects (
                name, project_type, organization, start_date, end_date,
                is_ongoing, description, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project.name,
                project.project_type.value,
                project.organization,
                project.start_date,
                project.end_date,
                int(project.is_ongoing),
                project.description,
                timestamp,
                timestamp,
            ),
        )
        project_id = cursor.lastrowid
        contribution_rows = [
            (project_id, position, contribution)
            for position, contribution in enumerate(project.contributions, start=1)
        ]
        technology_rows = [
            (project_id, position, technology)
            for position, technology in enumerate(project.tech_stack, start=1)
        ]
        connection.executemany(
            """
            INSERT INTO project_contributions (project_id, position, contribution)
            VALUES (?, ?, ?)
            """,
            contribution_rows,
        )
        connection.executemany(
            """
            INSERT INTO project_technologies (project_id, position, technology)
            VALUES (?, ?, ?)
            """,
            technology_rows,
        )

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
        print("Technologies:", connection.execute(
            """
            SELECT position, technology FROM project_technologies
            WHERE project_id = ? ORDER BY position
            """,
            (project_id,),
        ).fetchall())


if __name__ == "__main__":
    main()
