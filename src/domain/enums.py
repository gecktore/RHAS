from enum import StrEnum

class Grade(StrEnum):
    MS = "ms"
    C = "c"
    VS = "vs"
    GS = "gs"

    @property
    def capacity(self) -> int:
        return {
            Grade.MS: 8,
            Grade.C: 4,
            Grade.VS: 2,
            Grade.GS: 1,
        }[self]

    @property
    def allowed_floor(self) -> frozenset[int]:
        return {
            Grade.MS: frozenset({1, 2}),
            Grade.C: frozenset({2, 3}),
            Grade.VS: frozenset({4}),
            Grade.GS: frozenset({5}),
        }[self]


class Department(StrEnum):
    EDUCATION = "education"
    ENGINEERING = "engineering"
    ADMINISTRATION = "administration"