import sqlite3

from backend.app.paths import LEARNING_DATABASE_PATH


connection = sqlite3.connect(LEARNING_DATABASE_PATH)

try:
    connection.execute("BEGIN")

    connection.execute(
        "UPDATE projects SET description = ? WHERE id = ?",
        ("Temporary transaction value.", 1),
    )

    # Intentional error: this column does not exist.
    connection.execute(
        "UPDATE projects SET missing_column = ? WHERE id = ?",
        ("demo", 1),
    )

    connection.commit()
    print("Committed.")
except sqlite3.Error as error:
    connection.rollback()
    print("Rolled back:", error)
finally:
    connection.close()