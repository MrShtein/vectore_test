import argparse
import sys

from PyQt5.QtWidgets import QApplication

from database.connection import SQLiteConnection
from database.exceptions import DatabaseError
from database.repository import HierarchyRecordRepository
from services import BuildHierarchyTreeService
from services import HierarchyTreeError
from services.load_records import LoadHierarchyRecordsService
from ui import HierarchyTreeModel
from ui import MainWindow


def build_parser():
    parser = argparse.ArgumentParser(
        description="Load hierarchy records from an SQLite database."
    )
    parser.add_argument("db_path", help="Path to the SQLite database file.")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    app = QApplication(argv or sys.argv)

    connection = SQLiteConnection(args.db_path)
    repository = HierarchyRecordRepository(connection)
    load_records_service = LoadHierarchyRecordsService(repository)
    build_tree_service = BuildHierarchyTreeService()

    try:
        records = load_records_service.execute()
        tree = build_tree_service.execute(records)
    except (DatabaseError, HierarchyTreeError) as exc:
        print("Failed to load records: {0}".format(exc), file=sys.stderr)
        return 1

    model = HierarchyTreeModel(tree)
    window = MainWindow(model)
    window.show()

    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
