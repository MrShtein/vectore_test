class DatabaseError(Exception):
    pass


class DatabaseConnectionError(DatabaseError):
    pass


class DatabaseReadError(DatabaseError):
    pass


class DatabaseWriteError(DatabaseError):
    pass


class DatabaseUpdateError(DatabaseWriteError):
    pass


class DatabaseInsertError(DatabaseWriteError):
    pass
