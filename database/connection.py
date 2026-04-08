import sqlite3
from pathlib import Path

from .exceptions import DatabaseConnectionError


class SQLiteConnection:
    def __init__(self, db_path: str | Path) -> None:
        self._db_path: Path = Path(db_path)

    @property
    def db_path(self) -> Path:
        return self._db_path

    def connect(self) -> sqlite3.Connection:
        if not self._db_path.exists():
            raise DatabaseConnectionError(
                f"Database file does not exist: {self._db_path}"
            )

        try:
            connection = sqlite3.connect(self._db_path)
        except sqlite3.Error as exc:
            raise DatabaseConnectionError(
                f"Could not connect to SQLite database '{self._db_path}': {exc}"
            ) from exc

        connection.row_factory = sqlite3.Row
        return connection
