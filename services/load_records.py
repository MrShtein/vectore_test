class LoadHierarchyRecordsService(object):
    def __init__(self, repository):
        self._repository = repository

    def execute(self):
        return self._repository.get_all()
