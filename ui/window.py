from PyQt5.QtWidgets import QAbstractItemView
from PyQt5.QtWidgets import QHeaderView
from PyQt5.QtWidgets import QMainWindow
from PyQt5.QtWidgets import QTreeView

from .model import HierarchyTreeModel


class MainWindow(QMainWindow):
    def __init__(self, model, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Звенья управления")

        self.tree_view = QTreeView(self)
        self.tree_view.setModel(model)
        self.tree_view.setTreePosition(HierarchyTreeModel.COLUMN_NAME)
        self.tree_view.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tree_view.setSelectionMode(QAbstractItemView.SingleSelection)
        self.tree_view.setAlternatingRowColors(True)
        self.tree_view.setUniformRowHeights(True)
        self.tree_view.setHeaderHidden(True)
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

        self.setCentralWidget(self.tree_view)
        self.resize(900, 600)
