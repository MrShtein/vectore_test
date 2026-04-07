import unittest

from models.record import HierarchyRecord
from services.tree import BuildHierarchyTreeService
from services.tree import HierarchyTreeError


class BuildHierarchyTreeServiceTests(unittest.TestCase):
    def setUp(self):
        self.service = BuildHierarchyTreeService()

    def test_builds_tree_with_expected_structure(self):
        records = [
            HierarchyRecord(record_id=1, parent_id=None, name="Root", image=None, state=2),
            HierarchyRecord(record_id=2, parent_id=1, name="Child 1", image=None, state=1),
            HierarchyRecord(record_id=3, parent_id=1, name="Child 2", image=None, state=0),
            HierarchyRecord(record_id=4, parent_id=2, name="Leaf", image=None, state=2),
        ]

        tree = self.service.execute(records)

        self.assertIsNone(tree.record)
        self.assertEqual(1, tree.child_count())
        self.assertEqual("Root", tree.child(0).record.name)
        self.assertEqual(2, tree.child(0).child_count())
        self.assertEqual("Child 1", tree.child(0).child(0).record.name)
        self.assertEqual("Child 2", tree.child(0).child(1).record.name)
        self.assertEqual("Leaf", tree.child(0).child(0).child(0).record.name)

    def test_node_access_methods_return_expected_values(self):
        records = [
            HierarchyRecord(record_id=10, parent_id=None, name="Root", image=None, state=2),
            HierarchyRecord(record_id=11, parent_id=10, name="First", image=None, state=1),
            HierarchyRecord(record_id=12, parent_id=10, name="Second", image=None, state=0),
        ]

        tree = self.service.execute(records)
        root_record_node = tree.child(0)
        second_child = root_record_node.child(1)

        self.assertIs(root_record_node.parent_node(), tree)
        self.assertIs(second_child.parent_node(), root_record_node)
        self.assertEqual(0, root_record_node.child_index())
        self.assertEqual(1, second_child.child_index())
        self.assertIsNone(root_record_node.child(5))
        self.assertEqual(-1, tree.child_index())

    def test_raises_error_for_missing_parent(self):
        records = [
            HierarchyRecord(record_id=1, parent_id=999, name="Broken", image=None, state=2)
        ]

        with self.assertRaises(HierarchyTreeError):
            self.service.execute(records)

    def test_raises_error_for_duplicate_record_id(self):
        records = [
            HierarchyRecord(record_id=1, parent_id=None, name="Root", image=None, state=2),
            HierarchyRecord(record_id=1, parent_id=None, name="Duplicate", image=None, state=1),
        ]

        with self.assertRaises(HierarchyTreeError):
            self.service.execute(records)


if __name__ == "__main__":
    unittest.main()
