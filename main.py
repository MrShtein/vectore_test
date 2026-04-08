import argparse
import sys

from PyQt5.QtWidgets import QApplication

from database.connection import SQLiteConnection
from database.exceptions import DatabaseError
from database.repository import HierarchyRecordRepository
from services import BuildHierarchyTreeService
from services import CreateChildHierarchyItemService
from services import HierarchyTreeError
from services.load_records import LoadHierarchyRecordsService
from services import UpdateHierarchyItemNameService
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
    update_name_service = UpdateHierarchyItemNameService(repository)
    create_child_service = CreateChildHierarchyItemService(repository)

    try:
        records = load_records_service.execute()
        tree = build_tree_service.execute(records)
    except (DatabaseError, HierarchyTreeError) as exc:
        print("Failed to load records: {0}".format(exc), file=sys.stderr)
        return 1

    model = HierarchyTreeModel(
        tree,
        update_name_service=update_name_service,
        create_child_service=create_child_service,
    )
    window = MainWindow(model)
    window.show()

    return app.exec_()


if __name__ == "__main__":
    raise SystemExit(main())
