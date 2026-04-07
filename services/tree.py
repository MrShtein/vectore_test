from models.node import HierarchyNode


class HierarchyTreeError(Exception):
    pass


class BuildHierarchyTreeService(object):
    def execute(self, records):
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
                    "Record {0} references missing parent {1}.".format(
                        record.record_id,
                        record.parent_id,
                    )
                )

            parent.add_child(node)

        return root

    def _build_nodes(self, records):
        nodes_by_id = {}

        for record in records:
            if record.record_id in nodes_by_id:
                raise HierarchyTreeError(
                    "Found duplicate record id: {0}.".format(record.record_id)
                )

            nodes_by_id[record.record_id] = HierarchyNode(record=record)

        return nodes_by_id
