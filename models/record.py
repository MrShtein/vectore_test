from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class HierarchyRecord:
    record_id: int
    parent_id: Optional[int]
    name: Optional[str]
    image: bytes | str | None
    state: Optional[int]
