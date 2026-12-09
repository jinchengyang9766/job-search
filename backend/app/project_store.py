import sqlite3
from collections import defaultdict
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from backend.app.project import Project
from backend.app.project_history import build_creation_changes


class StoredProject(Project):
    project_id: int
    created_at: str
    updated_at: str


def get_project(project_id: int, *, database_path: Path) -> StoredProject | None:
    """Read one project and its ordered lists from a single SQLite snapshot."""
    database_uri = database_path.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(database_uri, uri=True)) as connection, connection:
        connection.row_factory = sqlite3.Row
        connection.execute("BEGIN")
        project = connection.execute(
            """
            SELECT id AS project_id, name, project_type, organization,
                   start_date, end_date, is_ongoing, description,
                   created_at, updated_at
            FROM projects
            WHERE id = ?
            """,
            (project_id,),
        ).fetchone()
        if project is None:
            return None

        contributions = connection.execute(
            """
            SELECT contribution FROM project_contributions
            WHERE project_id = ? ORDER BY position
            """,
            (project_id,),
        ).fetchall()
        technologies = connection.execute(
            """
            SELECT technology FROM project_technologies
            WHERE project_id = ? ORDER BY position
            """,
            (project_id,),
        ).fetchall()

    return _build_stored_project(
        project,
        [row["contribution"] for row in contributions],
        [row["technology"] for row in technologies],
    )


def list_projects(*, database_path: Path) -> list[StoredProject]:
    """Read all projects and their ordered lists from one database snapshot."""
    database_uri = database_path.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(database_uri, uri=True)) as connection, connection:
        connection.row_factory = sqlite3.Row
        connection.execute("BEGIN")
        projects = connection.execute(
            """
            SELECT id AS project_id, name, project_type, organization,
                   start_date, end_date, is_ongoing, description,
                   created_at, updated_at
            FROM projects
            ORDER BY id
            """
        ).fetchall()
        if not projects:
            return []

        contributions_by_project: dict[int, list[str]] = defaultdict(list)
        for row in connection.execute(
            """
            SELECT project_id, contribution FROM project_contributions
            ORDER BY project_id, position
            """
        ):
            contributions_by_project[row["project_id"]].append(row["contribution"])

        technologies_by_project: dict[int, list[str]] = defaultdict(list)
        for row in connection.execute(
            """
            SELECT project_id, technology FROM project_technologies
            ORDER BY project_id, position
            """
        ):
            technologies_by_project[row["project_id"]].append(row["technology"])

    return [
        _build_stored_project(
            project,
            contributions_by_project[project["project_id"]],
            technologies_by_project[project["project_id"]],
        )
        for project in projects
    ]


def _build_stored_project(
    project: sqlite3.Row, contributions: list[str], technologies: list[str]
) -> StoredProject:
    data = dict(project)
    data["is_ongoing"] = bool(project["is_ongoing"])
    data["contributions"] = contributions
    data["tech_stack"] = technologies
    return StoredProject.model_validate(data)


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
