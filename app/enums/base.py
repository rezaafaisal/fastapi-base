from enum import Enum


class BaseEnum(str, Enum):
    """
    Base enum that inherits from str so values serialize naturally
    in Pydantic schemas and can be stored as VARCHAR in the DB.

    Usage:
        class StatusEnum(BaseEnum):
            ACTIVE = "active"
            INACTIVE = "inactive"
    """

    @classmethod
    def values(cls) -> list[str]:
        return [e.value for e in cls]

    @classmethod
    def from_value(cls, value: str) -> "BaseEnum":
        for member in cls:
            if member.value == value:
                return member
        raise ValueError(f"{value!r} is not a valid {cls.__name__}")

    def __str__(self) -> str:
        return self.value


class StatusEnum(BaseEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
