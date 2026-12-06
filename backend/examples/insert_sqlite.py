import sqlite3

from backend.app.paths import LEARNING_DATABASE_PATH


connection = sqlite3.connect(LEARNING_DATABASE_PATH)

connection.execute(
    "INSERT INTO projects (name) VALUES (?)",
    ("Fictional Demo: Reading Tracker",),
)

connection.commit()
connection.close()

print("One fictional project was saved.")
