
from datetime import date
from pydantic import BaseModel, Field, model_validator
from pydantic import field_validator
from schemas.reservation import Reservation


class TravelRequest(BaseModel):

    destination: str

    start_date: date
    end_date: date

    number_of_travelers: int = Field(default=1, ge=1)

    budget: float = Field(gt=0)
    currency: str = "USD"

    interests: list[str] = Field(default_factory=list)

    accommodation_area: str | None = None

    preferred_transportation: list[str] = Field(
        default_factory=list
    )

    reservations: list[Reservation] = Field(
        default_factory=list
    )

    additional_requirements: str | None = None

    @field_validator(
        "interests",
        "preferred_transportation",
        "reservations",
        mode="before"
    )
    @classmethod
    def normalize_lists(cls, value):
        if value is None:
            return []

        return value

    @property
    def duration_days(self) -> int:
        return (self.end_date - self.start_date).days + 1

    @model_validator(mode="after")
    def validate_dates(self):
        if self.end_date < self.start_date:
            raise ValueError(
                "End date cannot be before start date."
            )

        return self
