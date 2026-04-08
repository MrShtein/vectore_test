from __future__ import annotations

from typing import Optional

from .record import HierarchyRecord


class HierarchyNode:
    def __init__(
        self,
        record: Optional[HierarchyRecord] = None,
        parent: HierarchyNode | None = None,
    ) -> None:
        self.record = record
        self.parent = parent
        self.children: list[HierarchyNode] = []

    def add_child(self, node: HierarchyNode) -> None:
        node.parent = self
        self.children.append(node)

    def insert_child(self, index: int, node: HierarchyNode) -> None:
        node.parent = self
        self.children.insert(index, node)

    def child(self, index: int) -> HierarchyNode | None:
        if index < 0 or index >= len(self.children):
            return None

        return self.children[index]

    def child_count(self) -> int:
        return len(self.children)

    def parent_node(self) -> HierarchyNode | None:
        return self.parent

    def child_index(self) -> int:
        if self.parent is None:
            return -1

        return self.parent.children.index(self)
