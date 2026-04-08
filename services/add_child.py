class CreateChildHierarchyItemService(object):
    DEFAULT_NAME = "Новый элемент"

    def __init__(self, repository):
        self._repository = repository

    def execute(self, parent_record):
        return self._repository.create_child(
            parent_id=parent_record.record_id,
            name=self.DEFAULT_NAME,
            image=parent_record.image,
            state=parent_record.state,
        )
