from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class Disruption(BaseModel):

    disruption_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    itinerary_id: str

    disruption_type: Literal[
        "flight_delay",
        "flight_cancellation",
        "transportation_delay",
        "weather",
        "attraction_closure",
        "reservation_change",
        "preference_change",
        "other"
    ]

    description: str

    reported_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    affected_activity_ids: list[str] = Field(
        default_factory=list
    )

    affected_reservation_ids: list[str] = Field(
        default_factory=list
    )

    delay_minutes: int | None = Field(
        default=None,
        ge=0
    )

    new_requirements: str | None = None