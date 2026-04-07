import sqlite3
from pathlib import Path

from .exceptions import DatabaseConnectionError


class SQLiteConnection(object):
    def __init__(self, db_path):
        self._db_path = Path(db_path)

    @property
    def db_path(self):
        return self._db_path

    def connect(self):
        if not self._db_path.exists():
            raise DatabaseConnectionError(
                "Database file does not exist: {0}".format(self._db_path)
            )

        try:
            connection = sqlite3.connect(self._db_path)
        except sqlite3.Error as exc:
            raise DatabaseConnectionError(
                "Could not connect to SQLite database '{0}': {1}".format(
                    self._db_path,
                    exc,
                )
            ) from exc

        connection.row_factory = sqlite3.Row
        return connection
