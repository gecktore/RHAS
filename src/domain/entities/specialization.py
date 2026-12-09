from dataclasses import dataclass, field
from uuid import UUID

@dataclass
class Specialisation:
    id: int
    name: str