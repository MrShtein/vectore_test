from PyQt5.QtCore import QAbstractItemModel
from PyQt5.QtCore import QModelIndex
from PyQt5.QtCore import Qt


class HierarchyTreeModel(QAbstractItemModel):
    COLUMN_ID = 0
    COLUMN_PARENT_ID = 1
    COLUMN_NAME = 2
    COLUMN_IMAGE = 3
    COLUMN_STATE = 4

    COLUMNS = (
        ("id", COLUMN_ID),
        ("id_parent", COLUMN_PARENT_ID),
        ("name", COLUMN_NAME),
        ("image", COLUMN_IMAGE),
        ("state", COLUMN_STATE),
    )

    def __init__(self, root_node, parent=None):
        super().__init__(parent)
        self._root_node = root_node

    def rowCount(self, parent=QModelIndex()):
        if parent.isValid() and parent.column() > 0:
            return 0

        parent_node = self._node_from_index(parent)
        return parent_node.child_count()

    def columnCount(self, parent=QModelIndex()):
        return len(self.COLUMNS)

    def index(self, row, column, parent=QModelIndex()):
        if not self.hasIndex(row, column, parent):
            return QModelIndex()

        parent_node = self._node_from_index(parent)
        child_node = parent_node.child(row)

        if child_node is None:
            return QModelIndex()

        return self.createIndex(row, column, child_node)

    def parent(self, index):
        if not index.isValid():
            return QModelIndex()

        node = index.internalPointer()
        parent_node = node.parent_node()

        if parent_node is None or parent_node is self._root_node:
            return QModelIndex()

        return self.createIndex(parent_node.child_index(), 0, parent_node)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or role != Qt.DisplayRole:
            return None

        node = index.internalPointer()
        if node.record is None:
            return None

        return self._value_for_column(node.record, index.column())

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if orientation != Qt.Horizontal or role != Qt.DisplayRole:
            return None

        if section < 0 or section >= len(self.COLUMNS):
            return None

        return self.COLUMNS[section][0]

    def flags(self, index):
        if not index.isValid():
            return Qt.NoItemFlags

        return Qt.ItemIsEnabled | Qt.ItemIsSelectable

    def _node_from_index(self, index):
        if index.isValid():
            return index.internalPointer()

        return self._root_node

    def _value_for_column(self, record, column):
        if column == self.COLUMN_ID:
            return record.record_id

        if column == self.COLUMN_PARENT_ID:
            return record.parent_id if record.parent_id is not None else ""

        if column == self.COLUMN_NAME:
            return record.name if record.name is not None else ""

        if column == self.COLUMN_IMAGE:
            return "Yes" if record.image else ""

        if column == self.COLUMN_STATE:
            return record.state if record.state is not None else ""

        return None
