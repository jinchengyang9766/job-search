import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from backend.app.project import Project
from backend.app.project_history import build_creation_changes


def create_manual_project(
    data: dict[str, object], *, confirmed: bool, database_path: Path
) -> int:
    """Validate and save one explicitly confirmed manual project."""
    if confirmed is not True:
        raise ValueError("Project creation requires explicit confirmation.")

    project = Project.model_validate(data)
    changes_json = build_creation_changes(project)

    # Open an initialized database without creating a file at a mistyped path.
    database_uri = database_path.resolve().as_uri() + "?mode=rw"
    with closing(sqlite3.connect(database_uri, uri=True)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        return _insert_project(connection, project, changes_json)


def _insert_project(
    connection: sqlite3.Connection, project: Project, changes_json: str
) -> int:
    timestamp = datetime.now(UTC).isoformat(timespec="seconds")

    with connection:
        connection.execute("BEGIN")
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
        connection.execute(
            """
            INSERT INTO project_history (
                project_id, operation, source_type, operated_at, changes
            )
            VALUES (?, 'create', 'manual', ?, ?)
            """,
            (project_id, timestamp, changes_json),
        )

    return project_id
