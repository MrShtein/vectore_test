import sqlite3
from contextlib import closing

from database.connection import SQLiteConnection
from database.exceptions import DatabaseInsertError
from database.exceptions import DatabaseReadError
from database.exceptions import DatabaseUpdateError
from models.record import HierarchyRecord


class HierarchyRecordRepository:
    def __init__(self, connection: SQLiteConnection) -> None:
        self._connection = connection

    def get_all(self) -> list[HierarchyRecord]:
        with closing(self._connection.connect()) as connection:
            try:
                query = """
                    SELECT id
                         , id_parent
                         , name
                         , image
                         , state
                    FROM hierarhy
                    ORDER BY id
                """
                rows = connection.execute(query).fetchall()
            except sqlite3.Error as exc:
                raise DatabaseReadError(f"Could not load hierarchy records: {exc}") from exc

        return [self._map_row(row) for row in rows]

    def update_name(self, record_id: int, name: str) -> None:
        with closing(self._connection.connect()) as connection:
            try:
                query = """
                    UPDATE hierarhy
                    SET name = ?
                    WHERE id = ?
                """
                cursor = connection.execute(query, (name, record_id))
                if cursor.rowcount == 0:
                    raise DatabaseUpdateError(
                        f"Could not update item name: record {record_id} was not found."
                    )
                connection.commit()
            except DatabaseUpdateError:
                raise
            except sqlite3.Error as exc:
                raise DatabaseUpdateError(
                    f"Could not update item name for record {record_id}: {exc}"
                ) from exc

    def create_child(
        self,
        parent_id: int,
        name: str,
        image: bytes | str | None,
        state: int | None,
    ) -> HierarchyRecord:
        with closing(self._connection.connect()) as connection:
            try:
                query = """
                    INSERT INTO hierarhy (
                        id_parent
                        , name
                        , image
                        , state
                    )
                    VALUES (?, ?, ?, ?)
                """
                cursor = connection.execute(query, (parent_id, name, image, state))
                connection.commit()
            except sqlite3.Error as exc:
                raise DatabaseInsertError(
                    f"Could not add child item for parent {parent_id}: {exc}"
                ) from exc

        if cursor.lastrowid is None:
            raise DatabaseInsertError(
                f"Could not add child item for parent {parent_id}: no record id returned."
            )

        return HierarchyRecord(
            record_id=cursor.lastrowid,
            parent_id=parent_id,
            name=name,
            image=image,
            state=state,
            )

    def _map_row(self, row: sqlite3.Row) -> HierarchyRecord:
        return HierarchyRecord(
            record_id=row["id"],
            parent_id=row["id_parent"],
            name=row["name"],
            image=row["image"],
            state=row["state"],
        )
