import argparse
import sys

from database.connection import SQLiteConnection
from database.exceptions import DatabaseError
from database.repository import HierarchyRecordRepository
from services.load_records import LoadHierarchyRecordsService


def build_parser():
    parser = argparse.ArgumentParser(
        description="Load hierarchy records from an SQLite database."
    )
    parser.add_argument("db_path", help="Path to the SQLite database file.")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    connection = SQLiteConnection(args.db_path)
    repository = HierarchyRecordRepository(connection)
    service = LoadHierarchyRecordsService(repository)

    try:
        records = service.execute()
    except DatabaseError as exc:
        print("Failed to load records: {0}".format(exc), file=sys.stderr)
        return 1

    print("Loaded {0} records.".format(len(records)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
