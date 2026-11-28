from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class User:
    name: str


@dataclass(frozen=True)
class Table:
    number: int
    seats: int


@dataclass(frozen=True)
class Booking:
    user_id: int
    table_id: int
    starts_at: datetime
    ends_at: datetime

    def __post_init__(self):
        if self.ends_at <= self.starts_at:
            raise ValueError("Конец должен быть позже начала")
