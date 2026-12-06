import json

from backend.app.project import Project


def build_creation_changes(project: Project) -> str:
    """Encode the initial values of a validated project for its creation event."""
    values = project.model_dump(mode="json")
    changes = {
        field: {"before": None, "after": value}
        for field, value in values.items()
    }
    return json.dumps(changes, ensure_ascii=False)
