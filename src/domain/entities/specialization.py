from dataclasses import dataclass


@dataclass(frozen=True)
class Specialization:
    id: int
    name: str