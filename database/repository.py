from contextlib import closing

from models.record import HierarchyRecord


class HierarchyRecordRepository(object):
    def __init__(self, connection):
        self._connection = connection

    def get_all(self):
        with closing(self._connection.connect()) as connection:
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

        return [self._map_row(row) for row in rows]

    def update_name(self, record_id, name):
        with closing(self._connection.connect()) as connection:
            query = """
                UPDATE hierarhy
                SET name = ?
                WHERE id = ?
            """
            connection.execute(query, (name, record_id))
            connection.commit()

    def create_child(self, parent_id, name, image, state):
        with closing(self._connection.connect()) as connection:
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

        return HierarchyRecord(
            record_id=cursor.lastrowid,
            parent_id=parent_id,
            name=name,
            image=image,
            state=state,
        )

    def _map_row(self, row):
        return HierarchyRecord(
            record_id=row["id"],
            parent_id=row["id_parent"],
            name=row["name"],
            image=row["image"],
            state=row["state"],
        )
