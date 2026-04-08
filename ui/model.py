from dataclasses import replace

from PyQt5.QtGui import QBrush
from PyQt5.QtGui import QColor
from PyQt5.QtGui import QIcon
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import QAbstractItemModel
from PyQt5.QtCore import QModelIndex
from PyQt5.QtCore import Qt
from PyQt5.QtCore import pyqtSignal

from models.node import HierarchyNode


class HierarchyTreeModel(QAbstractItemModel):
    operation_failed = pyqtSignal(str)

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

    STATE_BRUSHES = {
        0: QBrush(QColor("red")),
        1: QBrush(QColor("yellow")),
        2: QBrush(QColor("green")),
    }

    def __init__(
        self,
        root_node,
        update_name_service,
        create_child_service,
        parent=None,
    ):
        super().__init__(parent)
        self._root_node = root_node
        self._update_name_service = update_name_service
        self._create_child_service = create_child_service
        self._icon_cache = {}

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
        if not index.isValid():
            return None

        node = index.internalPointer()
        if node.record is None:
            return None

        if role == Qt.DisplayRole or role == Qt.EditRole:
            return self._value_for_column(node.record, index.column())

        if role == Qt.BackgroundRole:
            return self._background_for_state(node.record, index.column())

        if role == Qt.DecorationRole:
            return self._decoration_for_image(node.record, index.column())

        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if orientation != Qt.Horizontal or role != Qt.DisplayRole:
            return None

        if section < 0 or section >= len(self.COLUMNS):
            return None

        return self.COLUMNS[section][0]

    def flags(self, index):
        if not index.isValid():
            return Qt.NoItemFlags

        flags = Qt.ItemIsEnabled | Qt.ItemIsSelectable
        if index.column() == self.COLUMN_NAME:
            flags |= Qt.ItemIsEditable

        return flags

    def setData(self, index, value, role=Qt.EditRole):
        if (
            not index.isValid()
            or role != Qt.EditRole
            or index.column() != self.COLUMN_NAME
        ):
            return False

        node = index.internalPointer()
        if node.record is None:
            return False

        new_name = "" if value is None else str(value)
        if new_name == node.record.name:
            return False

        try:
            self._update_name_service.execute(node.record.record_id, new_name)
        except Exception as exc:
            self.operation_failed.emit(str(exc))
            return False

        node.record = replace(node.record, name=new_name)
        self.dataChanged.emit(index, index, [Qt.DisplayRole, Qt.EditRole])
        return True

    def add_child_to_index(self, parent_index):
        if not parent_index.isValid():
            return QModelIndex()

        parent_node = parent_index.internalPointer()
        if parent_node is None or parent_node.record is None:
            return QModelIndex()

        try:
            child_record = self._create_child_service.execute(parent_node.record)
        except Exception as exc:
            self.operation_failed.emit(str(exc))
            return QModelIndex()

        parent_row_index = self._row_index_for_parent(parent_index)
        child_row = parent_node.child_count()

        self.beginInsertRows(parent_row_index, child_row, child_row)
        child_node = HierarchyNode(record=child_record, parent=parent_node)
        parent_node.add_child(child_node)
        self.endInsertRows()

        return self.index(child_row, self.COLUMN_NAME, parent_row_index)

    def _node_from_index(self, index):
        if index.isValid():
            return index.internalPointer()

        return self._root_node

    def _row_index_for_parent(self, index):
        if not index.isValid():
            return QModelIndex()

        if index.column() == 0:
            return index

        return index.sibling(index.row(), 0)

    def _value_for_column(self, record, column):
        if column == self.COLUMN_ID:
            return record.record_id

        if column == self.COLUMN_PARENT_ID:
            return record.parent_id if record.parent_id is not None else ""

        if column == self.COLUMN_NAME:
            return record.name if record.name is not None else ""

        if column == self.COLUMN_IMAGE:
            return ""

        if column == self.COLUMN_STATE:
            return record.state if record.state is not None else ""

        return None

    def _background_for_state(self, record, column):
        if column != self.COLUMN_NAME:
            return None

        return self.STATE_BRUSHES.get(record.state)

    def _decoration_for_image(self, record, column):
        if column != self.COLUMN_IMAGE:
            return None

        return self._icon_for_image(record.image)

    def _icon_for_image(self, image_value):
        if not image_value:
            return None

        if image_value in self._icon_cache:
            return self._icon_cache[image_value]

        pixmap = QPixmap()

        if isinstance(image_value, bytes):
            if not pixmap.loadFromData(image_value):
                pixmap.loadFromData(image_value, "PNG")
        elif isinstance(image_value, str):
            if not pixmap.load(image_value):
                pixmap.load(image_value, "PNG")
        else:
            return None

        if pixmap.isNull():
            return None

        icon = QIcon(pixmap)
        self._icon_cache[image_value] = icon
        return icon
