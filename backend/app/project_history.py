import json
import sqlite3
from contextlib import closing
from pathlib import Path

from backend.app.project import Project


def build_creation_changes(project: Project) -> str:
    """Encode the initial values of a validated project for its creation event."""
    values = project.model_dump(mode="json")
    changes = {
        field: {"before": None, "after": value}
        for field, value in values.items()
    }
    return json.dumps(changes, ensure_ascii=False)


def build_update_changes(
    before: Project, after: Project
) -> dict[str, dict[str, object]]:
    """Return the before and after values of changed project fields."""
    before_values = before.model_dump(mode="json")
    after_values = after.model_dump(mode="json")

    changes: dict[str, dict[str, object]] = {}
    for field in Project.model_fields:
        old_value = before_values[field]
        new_value = after_values[field]
        if old_value != new_value:
            changes[field] = {"before": old_value, "after": new_value}
    return changes


def build_deletion_changes(project: Project) -> str:
    """Encode the project's final content for its deletion event."""
    values = project.model_dump(mode="json", include=set(Project.model_fields))
    changes = {
        field: {"before": value, "after": None}
        for field, value in values.items()
    }
    return json.dumps(changes, ensure_ascii=False)


def list_project_history(
    project_id: int, *, database_path: Path
) -> list[dict[str, object]]:
    """Return a project's history in event-ID order."""
    database_uri = database_path.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(database_uri, uri=True)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT id, project_id, operation, source_type, operated_at, changes,
                   source_file_id, source_filename
            FROM project_history
            WHERE project_id = ?
            ORDER BY id
            """,
            (project_id,),
        ).fetchall()

    events = []
    for row in rows:
        event = dict(row)
        event["changes"] = json.loads(row["changes"])
        events.append(event)
    return events
