import sqlite3

from backend.app.paths import BACKGROUND_DATABASE_PATH, PROJECT_ROOT


schema_path = PROJECT_ROOT / "backend" / "app" / "schema.sql"
connection = sqlite3.connect(BACKGROUND_DATABASE_PATH)

try:
    connection.execute("PRAGMA foreign_keys = ON")
    sql = schema_path.read_text(encoding="utf-8")
    connection.executescript(sql)

    columns = connection.execute(
        "PRAGMA table_info(projects)"
    ).fetchall()

    print("Projects table ready.")
    print([column[1] for column in columns])

    contribution_columns = connection.execute(
    "PRAGMA table_info(project_contributions)"
    ).fetchall()

    print("Contribution columns:", [
        column[1] for column in contribution_columns
    ])
    print("Foreign keys:", connection.execute(
        "PRAGMA foreign_keys"
    ).fetchone())

    technology_columns = connection.execute(
        "PRAGMA table_info(project_technologies)"
    ).fetchall()
    print("Technology columns:", [
        column[1] for column in technology_columns
    ])

    indexes = connection.execute(
        "PRAGMA index_list(project_technologies)"
    ).fetchall()
    print("Technology indexes:", [index[1] for index in indexes])

    history_columns = connection.execute(
        "PRAGMA table_info(project_history)"
    ).fetchall()

    print("History columns:", [
        column[1] for column in history_columns
    ])
finally:
    connection.close()