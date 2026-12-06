import sqlite3

from backend.app.paths import LEARNING_DATABASE_PATH


connection = sqlite3.connect(LEARNING_DATABASE_PATH)
print("Connected.")

connection.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
    )
""")
print("Projects table is ready.")

connection.close()
print("Connection closed.")
