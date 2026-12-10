
from datetime import time, timedelta

from schemas import Itinerary, TravelRequest
from tools.attraction_tools import load_attractions


def validate_itinerary(
    itinerary: Itinerary,
    travel_request: TravelRequest | None = None
) -> dict:

    errors = []
    warnings = []

    # 1. Budget validation
    if not itinerary.is_within_budget:
        errors.append(
            f"Budget exceeded by "
            f"{-itinerary.remaining_budget:.2f} "
            f"{itinerary.currency}."
        )

    # 2. Date coverage validation
    expected_dates = {
        itinerary.start_date + timedelta(days=i)
        for i in range(
            (itinerary.end_date - itinerary.start_date).days + 1
        )
    }

    actual_dates = [day.date for day in itinerary.days]

    if set(actual_dates) != expected_dates:
        errors.append("Itinerary contains missing or invalid dates.")

    if len(actual_dates) != len(set(actual_dates)):
        errors.append("Itinerary contains duplicate dates.")

    # Load local attraction information
    attractions = {}

    if "bangkok" in itinerary.destination.lower():
        attractions = {
            attraction["name"].lower(): attraction
            for attraction in load_attractions("Bangkok")
        }

    for day in itinerary.days:

        activities = sorted(
            day.activities,
            key=lambda activity: activity.start_time
        )

        # 3. Schedule overlap validation
        for i, current in enumerate(activities):

            for previous in activities[:i]:

                if current.start_time < previous.end_time:
                    errors.append(
                        f"Day {day.day_number}: "
                        f"{previous.name} overlaps with "
                        f"{current.name}."
                    )

        # 4. Attraction opening hours validation
        for activity in activities:

            if activity.category != "sightseeing":
                continue

            attraction = attractions.get(
                activity.name.lower()
            )

            if attraction is None:
                warnings.append(
                    f"Attraction information unavailable: "
                    f"{activity.name}."
                )
                continue

            opening = attraction.get("opening_time")
            closing = attraction.get("closing_time")
            open_days = attraction.get("open_days")

            if opening and closing:

                if (
                    activity.start_time < time.fromisoformat(opening)
                    or activity.end_time > time.fromisoformat(closing)
                ):
                    errors.append(
                        f"{activity.name} is scheduled "
                        f"outside opening hours."
                    )

            else:
                warnings.append(
                    f"Opening hours unknown: {activity.name}."
                )

            if open_days:

                if day.date.strftime("%A") not in open_days:
                    errors.append(
                        f"{activity.name} is closed on "
                        f"{day.date.strftime('%A')}."
                    )

            last_admission = attraction.get(
                "last_admission_time"
            )

            if last_admission:
                if activity.start_time > time.fromisoformat(
                    last_admission
                ):
                    errors.append(
                        f"{activity.name}: arrival is after "
                        f"the last admission time."
                    )

    # 5. Fixed reservation validation
    if travel_request is not None:

        for reservation in travel_request.reservations:

            if not reservation.is_fixed:
                continue

            matching = [
                (day, activity)
                for day in itinerary.days
                for activity in day.activities
                if activity.reservation_id
                == reservation.reservation_id
            ]

            if len(matching) != 1:
                errors.append(
                    f"Missing or duplicate fixed reservation: "
                    f"{reservation.name}."
                )
                continue

            day, activity = matching[0]

            if (
                not activity.is_fixed
                or day.date != reservation.start_datetime.date()
                or activity.start_time
                != reservation.start_datetime.time()
            ):
                errors.append(
                    f"Fixed reservation modified: "
                    f"{reservation.name}."
                )

            if reservation.end_datetime is not None:

                if (
                    day.date != reservation.end_datetime.date()
                    or activity.end_time
                    != reservation.end_datetime.time()
                ):
                    errors.append(
                        f"Reservation end time mismatch: "
                        f"{reservation.name}."
                    )

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "total_estimated_cost": itinerary.total_estimated_cost,
        "remaining_budget": itinerary.remaining_budget
    }
