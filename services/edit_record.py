class UpdateHierarchyItemNameService(object):
    def __init__(self, repository):
        self._repository = repository

    def execute(self, record_id, name):
        self._repository.update_name(record_id, name)
