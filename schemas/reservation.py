
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class Reservation(BaseModel):
    reservation_id: str

    reservation_type: Literal[
        "flight",
        "hotel",
        "train",
        "bus",
        "restaurant",
        "activity",
        "other"
    ]

    name: str
    location: str

    start_datetime: datetime
    end_datetime: datetime | None = None

    cost: float = Field(default=0, ge=0)
    currency: str = "USD"

    is_fixed: bool = True

    notes: str | None = None
