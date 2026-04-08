from database.repository import HierarchyRecordRepository
from models.record import HierarchyRecord


class LoadHierarchyRecordsService:
    def __init__(self, repository: HierarchyRecordRepository) -> None:
        self._repository = repository

    def execute(self) -> list[HierarchyRecord]:
        return self._repository.get_all()
