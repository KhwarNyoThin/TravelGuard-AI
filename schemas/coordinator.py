
from typing import Literal

from pydantic import BaseModel, Field

from schemas.travel_request import TravelRequest

from pydantic import BaseModel, Field, field_validator


class DisruptionRequest(BaseModel):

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
    delay_minutes: int | None = Field(default=None, ge=0)
    new_requirements: str | None = None


class CoordinatorResponse(BaseModel):

    intent: Literal[
        "plan_trip",
        "replan_trip",
        "clarification",
        "general"
    ]

    travel_request: TravelRequest | None = None
    disruption: DisruptionRequest | None = None

    missing_fields: list[str] = Field(
        default_factory=list
    )

    message: str = ""

    @field_validator("message", mode="before")
    @classmethod
    def normalize_message(cls, value):
        if value is None:
            return ""

        return value
