from __future__ import annotations

from dataclasses import replace

from PyQt5.QtGui import QBrush
from PyQt5.QtGui import QColor
from PyQt5.QtGui import QIcon
from PyQt5.QtGui import QPixmap
from PyQt5.QtCore import QAbstractItemModel
from PyQt5.QtCore import QModelIndex
from PyQt5.QtCore import QObject
from PyQt5.QtCore import Qt
from PyQt5.QtCore import pyqtSignal

from models.node import HierarchyNode
from models.record import HierarchyRecord


class HierarchyTreeModel(QAbstractItemModel):
    name_edit_requested = pyqtSignal(object, str, str)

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
        root_node: HierarchyNode,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)
        self._root_node = root_node
        self._icon_cache: dict[bytes | str, QIcon] = {}

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        if parent.isValid() and parent.column() > 0:
            return 0

        parent_node = self._node_from_index(parent)
        return parent_node.child_count()

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return len(self.COLUMNS)

    def index(
        self,
        row: int,
        column: int,
        parent: QModelIndex = QModelIndex(),
    ) -> QModelIndex:
        if not self.hasIndex(row, column, parent):
            return QModelIndex()

        parent_node = self._node_from_index(parent)
        child_node = parent_node.child(row)

        if child_node is None:
            return QModelIndex()

        return self.createIndex(row, column, child_node)

    def parent(self, index: QModelIndex) -> QModelIndex:
        if not index.isValid():
            return QModelIndex()

        node = index.internalPointer()
        parent_node = node.parent_node()

        if parent_node is None or parent_node is self._root_node:
            return QModelIndex()

        return self.createIndex(parent_node.child_index(), 0, parent_node)

    def data(self, index: QModelIndex, role: int = Qt.DisplayRole) -> object | None:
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

    def headerData(
        self,
        section: int,
        orientation: Qt.Orientation,
        role: int = Qt.DisplayRole,
    ) -> object | None:
        if orientation != Qt.Horizontal or role != Qt.DisplayRole:
            return None

        if section < 0 or section >= len(self.COLUMNS):
            return None

        return self.COLUMNS[section][0]

    def flags(self, index: QModelIndex) -> Qt.ItemFlags:
        if not index.isValid():
            return Qt.NoItemFlags

        flags = Qt.ItemIsEnabled | Qt.ItemIsSelectable
        if index.column() == self.COLUMN_NAME:
            flags |= Qt.ItemIsEditable

        return flags

    def setData(self, index: QModelIndex, value: object, role: int = Qt.EditRole) -> bool:
        if (
            not index.isValid()
            or role != Qt.EditRole
            or index.column() != self.COLUMN_NAME
        ):
            return False

        node = index.internalPointer()
        if node.record is None:
            return False

        old_name = "" if node.record.name is None else str(node.record.name)
        new_name = "" if value is None else str(value).strip()
        if new_name == old_name:
            return False

        self.update_node_name(node, new_name)
        self.name_edit_requested.emit(node, old_name, new_name)
        return True

    def update_node_name(self, node: HierarchyNode, new_name: str) -> None:
        node.record = replace(node.record, name=new_name)
        name_index = self.index_for_node(node, self.COLUMN_NAME)
        self.dataChanged.emit(name_index, name_index, [Qt.DisplayRole, Qt.EditRole])

    def append_child_record(
        self,
        parent_index: QModelIndex,
        child_record: HierarchyRecord,
    ) -> QModelIndex:
        if not parent_index.isValid():
            return QModelIndex()

        parent_node = parent_index.internalPointer()
        if parent_node is None:
            return QModelIndex()

        parent_row_index = self._row_index_for_parent(parent_index)
        child_row = parent_node.child_count()

        self.beginInsertRows(parent_row_index, child_row, child_row)
        child_node = HierarchyNode(record=child_record, parent=parent_node)
        parent_node.insert_child(child_row, child_node)
        self.endInsertRows()

        return self.index(child_row, self.COLUMN_NAME, parent_row_index)

    def _node_from_index(self, index: QModelIndex) -> HierarchyNode:
        if index.isValid():
            return index.internalPointer()

        return self._root_node

    def _row_index_for_parent(self, index: QModelIndex) -> QModelIndex:
        if not index.isValid():
            return QModelIndex()

        if index.column() == 0:
            return index

        return index.sibling(index.row(), 0)

    def index_for_node(self, node: HierarchyNode, column: int) -> QModelIndex:
        parent_node = node.parent_node()
        if parent_node is None or parent_node is self._root_node:
            parent_index = QModelIndex()
        else:
            parent_index = self.index_for_node(parent_node, 0)

        return self.index(node.child_index(), column, parent_index)

    def _value_for_column(
        self,
        record: HierarchyRecord,
        column: int,
    ) -> int | str | None:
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

    def _background_for_state(
        self,
        record: HierarchyRecord,
        column: int,
    ) -> QBrush | None:
        if column != self.COLUMN_NAME:
            return None

        return self.STATE_BRUSHES.get(record.state)

    def _decoration_for_image(
        self,
        record: HierarchyRecord,
        column: int,
    ) -> QIcon | None:
        if column != self.COLUMN_IMAGE:
            return None

        return self._icon_for_image(record.image)

    def _icon_for_image(self, image_value: bytes | str | None) -> QIcon | None:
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
