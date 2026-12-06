import sqlite3

from backend.app.paths import LEARNING_DATABASE_PATH


connection = sqlite3.connect(LEARNING_DATABASE_PATH)

try:
    connection.execute(
        "UPDATE projects SET description = ? WHERE id = ?",
        ("Temporary fictional description.", 1),
    )

    row = connection.execute(
        "SELECT id, description FROM projects WHERE id = ?",
        (1,),
    ).fetchone()
    print("Before rollback:", row)

    connection.rollback()
    print("Rolled back.")
finally:
    connection.close()