from datetime import date, time
from typing import Literal
from uuid import uuid4

from pydantic import (
    BaseModel,
    Field,
    model_validator,
    field_validator
)

class Activity(BaseModel):

    activity_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    name: str

    category: Literal[
        "sightseeing",
        "food",
        "shopping",
        "transportation",
        "accommodation",
        "entertainment",
        "relaxation",
        "other"
    ]

    location: str

    start_time: time
    end_time: time

    estimated_cost: float = Field(default=0, ge=0)
    currency: str = "USD"

    transportation: str | None = None

    is_fixed: bool = False
    reservation_id: str | None = None

    description: str | None = None
    source_url: str | None = None

    @model_validator(mode="after")
    def validate_time(self):
        if self.end_time <= self.start_time:
            raise ValueError(
                "End time must be after start time."
            )
        return self

    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls, value):

        if not isinstance(value, str):
            return value

        value = value.strip().lower()

        aliases = {
            "culture": "sightseeing",
            "cultural": "sightseeing",
            "history": "sightseeing",
            "photography": "sightseeing",
            "museum": "sightseeing",
            "religious": "sightseeing",
            "restaurant": "food",
            "cafe": "food",
            "dining": "food",
            "transport": "transportation",
            "hotel": "accommodation",
            "leisure": "relaxation"
        }

        return aliases.get(value, value)


class DayPlan(BaseModel):

    day_number: int = Field(ge=1)

    date: date

    title: str | None = None

    activities: list[Activity] = Field(
        default_factory=list
    )

    notes: str | None = None

    @property
    def total_estimated_cost(self) -> float:
        return round(
            sum(
                activity.estimated_cost
                for activity in self.activities
            ),
            2
        )

class Itinerary(BaseModel):

    itinerary_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    destination: str

    start_date: date
    end_date: date

    number_of_travelers: int = Field(ge=1)

    budget: float = Field(gt=0)
    currency: str = "USD"

    days: list[DayPlan] = Field(
        default_factory=list
    )

    version: int = Field(default=1, ge=1)

    status: Literal[
        "draft",
        "approved",
        "superseded"
    ] = "draft"

    previous_itinerary_id: str | None = None

    notes: str | None = None

    @property
    def total_estimated_cost(self) -> float:
        return round(
            sum(
                day.total_estimated_cost
                for day in self.days
            ),
            2
        )

    @property
    def remaining_budget(self) -> float:
        return round(
            self.budget - self.total_estimated_cost,
            2
        )

    @property
    def is_within_budget(self) -> bool:
        return self.total_estimated_cost <= self.budget

    @model_validator(mode="after")
    def validate_itinerary(self):

        if self.end_date < self.start_date:
            raise ValueError(
                "End date cannot be before start date."
            )

        for day in self.days:

            if not self.start_date <= day.date <= self.end_date:
                raise ValueError(
                    "Day plan is outside the travel dates."
                )

            for activity in day.activities:
                if activity.currency != self.currency:
                    raise ValueError(
                        "Activity currency must match itinerary currency."
                    )

        return self