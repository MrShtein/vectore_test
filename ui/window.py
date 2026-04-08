from PyQt5.QtCore import QModelIndex
from PyQt5.QtCore import QPoint
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QAction
from PyQt5.QtWidgets import QAbstractItemView
from PyQt5.QtWidgets import QHeaderView
from PyQt5.QtWidgets import QMainWindow
from PyQt5.QtWidgets import QMenu
from PyQt5.QtWidgets import QMessageBox
from PyQt5.QtWidgets import QToolBar
from PyQt5.QtWidgets import QTreeView
from PyQt5.QtWidgets import QWidget

from database.exceptions import DatabaseError
from models.node import HierarchyNode
from services.add_child import CreateChildHierarchyItemService
from services.edit_record import UpdateHierarchyItemNameService

from .model import HierarchyTreeModel


class MainWindow(QMainWindow):
    def __init__(
        self,
        model: HierarchyTreeModel,
        update_name_service: UpdateHierarchyItemNameService,
        create_child_service: CreateChildHierarchyItemService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Звенья управления")
        self._update_name_service = update_name_service
        self._create_child_service = create_child_service

        self.tree_view = QTreeView(self)
        self.tree_view.setModel(model)
        self.tree_view.setTreePosition(HierarchyTreeModel.COLUMN_NAME)
        self.tree_view.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tree_view.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tree_view.setEditTriggers(
            QAbstractItemView.DoubleClicked
            | QAbstractItemView.EditKeyPressed
            | QAbstractItemView.SelectedClicked
        )
        self.tree_view.setAlternatingRowColors(True)
        self.tree_view.setUniformRowHeights(True)
        self.tree_view.setHeaderHidden(True)
        self.tree_view.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree_view.expandAll()

        header = self.tree_view.header()
        header.setSectionResizeMode(
            HierarchyTreeModel.COLUMN_NAME,
            QHeaderView.ResizeToContents,
        )
        header.setSectionResizeMode(
            HierarchyTreeModel.COLUMN_IMAGE,
            QHeaderView.ResizeToContents,
        )

        self.tree_view.hideColumn(HierarchyTreeModel.COLUMN_ID)
        self.tree_view.hideColumn(HierarchyTreeModel.COLUMN_PARENT_ID)
        self.tree_view.hideColumn(HierarchyTreeModel.COLUMN_STATE)

        self.add_child_action = QAction("Добавить дочерний элемент", self)
        self.add_child_action.setEnabled(False)
        self.add_child_action.triggered.connect(self._add_child_element)

        toolbar = QToolBar("Actions", self)
        toolbar.setMovable(False)
        toolbar.addAction(self.add_child_action)
        self.addToolBar(toolbar)

        self.tree_view.customContextMenuRequested.connect(self._show_context_menu)
        self.tree_view.selectionModel().selectionChanged.connect(
            self._update_actions_state
        )
        model.name_edit_requested.connect(self._save_name_change)

        self.setCentralWidget(self.tree_view)
        self.resize(320, 600)

    def _current_tree_index(self) -> QModelIndex:
        current_index = self.tree_view.currentIndex()
        if not current_index.isValid():
            return current_index

        if current_index.column() == HierarchyTreeModel.COLUMN_NAME:
            return current_index

        return current_index.sibling(current_index.row(), HierarchyTreeModel.COLUMN_NAME)

    def _update_actions_state(self) -> None:
        self.add_child_action.setEnabled(self._current_tree_index().isValid())

    def _show_context_menu(self, position: QPoint) -> None:
        index = self.tree_view.indexAt(position)
        if index.isValid():
            self.tree_view.setCurrentIndex(index)
            self._update_actions_state()

        menu = QMenu(self)
        menu.addAction(self.add_child_action)
        menu.exec_(self.tree_view.viewport().mapToGlobal(position))

    def _add_child_element(self) -> None:
        parent_index = self._current_tree_index()
        if not parent_index.isValid():
            return

        parent_node = parent_index.internalPointer()
        if parent_node is None or parent_node.record is None:
            return

        try:
            child_record = self._create_child_service.execute(parent_node.record)
        except DatabaseError as exc:
            self._show_error(str(exc))
            return

        new_index = self.tree_view.model().append_child_record(parent_index, child_record)
        self.tree_view.expand(parent_index)
        self.tree_view.scrollTo(new_index)
        self.tree_view.setCurrentIndex(new_index)
        self.tree_view.edit(new_index)

    def _save_name_change(
        self,
        node: HierarchyNode,
        old_name: str,
        new_name: str,
    ) -> None:
        try:
            self._update_name_service.execute(node.record.record_id, new_name)
        except DatabaseError as exc:
            self.tree_view.model().update_node_name(node, old_name)
            self._show_error(str(exc))

    def _show_error(self, message: str) -> None:
        QMessageBox.warning(self, "Ошибка", message)
