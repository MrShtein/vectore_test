from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class HierarchyRecord(object):
    record_id: int
    parent_id: Optional[int]
    name: Optional[str]
    image: Optional[bytes]
    state: Optional[int]
