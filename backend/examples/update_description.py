import sqlite3

from backend.app.paths import LEARNING_DATABASE_PATH


project_id = 1
description = "A fictional app for tracking books."

connection = sqlite3.connect(LEARNING_DATABASE_PATH)

try:
    cursor = connection.execute(
        "UPDATE projects SET description = ? WHERE id = ?",
        (description, project_id),
    )

    if cursor.rowcount == 0:
        print("Project not found.")
    else:
        connection.commit()
        print("Description saved.")
finally:
    connection.close()