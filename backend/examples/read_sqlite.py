import sqlite3

from backend.app.paths import LEARNING_DATABASE_PATH


def get_project(project_id):
    connection = sqlite3.connect(LEARNING_DATABASE_PATH)

    cursor = connection.execute(
        "SELECT id, name FROM projects WHERE id = ?",
        (project_id,),
    )
    row = cursor.fetchone()

    connection.close()
    return row


if __name__ == "__main__":
    project = get_project(1)

    if project is None:
        print("Project not found.")
    else:
        print(project)
