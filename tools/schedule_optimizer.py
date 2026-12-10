
from datetime import datetime, timedelta

from schemas import Itinerary, DayPlan


def optimize_day_schedule(day: DayPlan) -> DayPlan:

    optimized_day = day.model_copy(deep=True)

    activities = sorted(
        optimized_day.activities,
        key=lambda activity: activity.start_time
    )

    previous_end = None

    for activity in activities:

        start = datetime.combine(
            day.date,
            activity.start_time
        )

        end = datetime.combine(
            day.date,
            activity.end_time
        )

        duration = end - start

        if previous_end is not None and start < previous_end:

            if not activity.is_fixed:

                new_start = previous_end + timedelta(minutes=10)
                new_end = new_start + duration

                if new_end.date() == day.date:

                    activity.start_time = new_start.time()
                    activity.end_time = new_end.time()

                    end = new_end

        if previous_end is None:
            previous_end = end
        else:
            previous_end = max(previous_end, end)

    optimized_day.activities = activities

    return optimized_day


def optimize_itinerary(itinerary: Itinerary) -> Itinerary:

    optimized = itinerary.model_copy(deep=True)

    optimized.days = [
        optimize_day_schedule(day)
        for day in optimized.days
    ]

    return optimized
