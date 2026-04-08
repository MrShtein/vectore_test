from database.repository import HierarchyRecordRepository


class UpdateHierarchyItemNameService:
    def __init__(self, repository: HierarchyRecordRepository) -> None:
        self._repository = repository

    def execute(self, record_id: int, name: str) -> None:
        self._repository.update_name(record_id, name)
