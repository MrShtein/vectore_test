from typing import Optional

from .record import HierarchyRecord


class HierarchyNode(object):
    def __init__(self, record: Optional[HierarchyRecord] = None, parent=None):
        self.record = record
        self.parent = parent
        self.children = []

    def add_child(self, node):
        node.parent = self
        self.children.append(node)

    def child(self, index):
        if index < 0 or index >= len(self.children):
            return None

        return self.children[index]

    def child_count(self):
        return len(self.children)

    def parent_node(self):
        return self.parent

    def child_index(self):
        if self.parent is None:
            return -1

        return self.parent.children.index(self)
