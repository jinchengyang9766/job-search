import sqlite3

from backend.app.paths import LEARNING_DATABASE_PATH


connection = sqlite3.connect(LEARNING_DATABASE_PATH)

try:
    columns = connection.execute(
        "PRAGMA table_info(projects)"
    ).fetchall()
    column_names = {column[1] for column in columns}

    if "description" not in column_names:
        connection.execute(
            "ALTER TABLE projects ADD COLUMN description TEXT"
        )

    rows = connection.execute(
        "SELECT id, name, description FROM projects ORDER BY id"
    ).fetchall()
    print(rows)
finally:
    connection.close()
