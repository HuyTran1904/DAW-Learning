"""Project-local preferences, with an environment default for unattended launches."""
from pathlib import Path
import os

from .history import database


def model_name(path: Path) -> str:
    with database(path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        row = conn.execute("SELECT value FROM preferences WHERE key='ollama_model'").fetchone()
        return row[0] if row else os.getenv("COACH_OLLAMA_MODEL","").strip()


def set_model(path: Path, name: str) -> None:
    if len(name)>150 or any(c.isspace() for c in name.strip()):
        raise ValueError("Tên model không chứa khoảng trắng và tối đa 150 ký tự.")
    with database(path) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        conn.execute("INSERT OR REPLACE INTO preferences VALUES('ollama_model',?)", (name.strip(),))
