
from typing import Literal

from pydantic import BaseModel, Field

from schemas.travel_request import TravelRequest

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator
)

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

    @model_validator(mode="before")
    @classmethod
    def normalize_travel_request(cls, data):

        if not isinstance(data, dict):
            return data

        if data.get("intent") != "plan_trip":
            data["travel_request"] = None

            return data

        request = data.get("travel_request") or {}

        required_fields = [
            "destination",
            "start_date",
            "end_date",
            "number_of_travelers",
            "budget",
            "currency"
        ]

        missing_fields = [
            field
            for field in required_fields
            if request.get(field) is None
            or request.get(field) == ""
        ]

        if missing_fields:

            field_labels = {
                "destination": "destination",
                "start_date": "start date",
                "end_date": "end date",
                "number_of_travelers": "number of travelers",
                "budget": "budget",
                "currency": "budget currency"
            }

            missing_labels = ", ".join(
                field_labels[field]
                for field in missing_fields
            )

            data["intent"] = "clarification"
            data["travel_request"] = None
            data["disruption"] = None
            data["missing_fields"] = missing_fields

            data["message"] = (
                f"Could you please provide your "
                f"{missing_labels}?"
            )

        return data
