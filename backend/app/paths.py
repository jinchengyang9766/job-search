"""Paths anchored to the project location rather than the working directory."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
LEARNING_DATABASE_PATH = PROJECT_ROOT / "data" / "p2_learning.sqlite3"
BACKGROUND_DATABASE_PATH = PROJECT_ROOT / "data" / "background.sqlite3"
