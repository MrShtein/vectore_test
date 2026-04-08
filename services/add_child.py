from database.repository import HierarchyRecordRepository
from models.record import HierarchyRecord


class CreateChildHierarchyItemService:
    DEFAULT_NAME: str = "Новый элемент"

    def __init__(self, repository: HierarchyRecordRepository) -> None:
        self._repository = repository

    def execute(self, parent_record: HierarchyRecord) -> HierarchyRecord:
        return self._repository.create_child(
            parent_id=parent_record.record_id,
            name=self.DEFAULT_NAME,
            image=parent_record.image,
            state=parent_record.state,
        )
