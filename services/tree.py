from models.record import HierarchyRecord
from models.node import HierarchyNode


class HierarchyTreeError(Exception):
    pass


class BuildHierarchyTreeService:
    def execute(self, records: list[HierarchyRecord]) -> HierarchyNode:
        root = HierarchyNode()
        nodes_by_id = self._build_nodes(records)

        for record in records:
            node = nodes_by_id[record.record_id]

            if record.parent_id is None:
                root.add_child(node)
                continue

            parent = nodes_by_id.get(record.parent_id)
            if parent is None:
                raise HierarchyTreeError(
                    f"Record {record.record_id} references missing parent "
                    f"{record.parent_id}."
                )

            parent.add_child(node)

        return root

    def _build_nodes(self, records: list[HierarchyRecord]) -> dict[int, HierarchyNode]:
        nodes_by_id: dict[int, HierarchyNode] = {}

        for record in records:
            if record.record_id in nodes_by_id:
                raise HierarchyTreeError(
                    f"Found duplicate record id: {record.record_id}."
                )

            nodes_by_id[record.record_id] = HierarchyNode(record=record)

        return nodes_by_id
