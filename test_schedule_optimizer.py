
from schemas import Activity, DayPlan
from tools.schedule_optimizer import optimize_day_schedule


def main():

    day = DayPlan(
        day_number=1,
        date="2027-01-08",
        title="Bangkok Cultural Tour",
        activities=[
            Activity(
                name="Grand Palace",
                category="sightseeing",
                location="Bangkok",
                start_time="09:00:00",
                end_time="11:00:00",
                estimated_cost=28.57
            ),
            Activity(
                name="Wat Pho",
                category="sightseeing",
                location="Bangkok",
                start_time="10:30:00",
                end_time="12:00:00",
                estimated_cost=17.14
            )
        ]
    )

    print("--- Before Optimization ---")

    for activity in day.activities:
        print(
            activity.name,
            activity.start_time,
            activity.end_time
        )

    optimized_day = optimize_day_schedule(day)

    print("\n--- After Optimization ---")

    for activity in optimized_day.activities:
        print(
            activity.name,
            activity.start_time,
            activity.end_time
        )


if __name__ == "__main__":
    main()
