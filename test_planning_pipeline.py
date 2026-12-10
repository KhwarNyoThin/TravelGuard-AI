
from schemas import TravelRequest
from pipelines import PlanningPipeline


def main():

    travel_request = TravelRequest(
        destination="Bangkok, Thailand",
        start_date="2027-01-08",
        end_date="2027-01-08",
        number_of_travelers=2,
        budget=100,
        currency="USD",
        interests=[
            "culture",
            "history",
            "sightseeing"
        ],
        accommodation_area="Pratunam",
        preferred_transportation=[
            "BTS",
            "MRT",
            "walking"
        ],
        additional_requirements=(
            "Budget excludes flights and accommodation."
        )
    )

    pipeline = PlanningPipeline(max_attempts=2)

    result = pipeline.run(travel_request)

    itinerary = result["itinerary"]
    validation = result["validation"]

    print("\n--- Pipeline Result ---")
    print("Success:", result["success"])
    print("Attempts:", result["attempts"])

    print("\n--- Validation ---")
    print("Valid:", validation["is_valid"])
    print("Errors:", validation["errors"])
    print("Warnings:", validation["warnings"])

    print("\n--- Budget Summary ---")
    print("Budget:", itinerary.budget)
    print("Total cost:", itinerary.total_estimated_cost)
    print("Remaining:", itinerary.remaining_budget)

    print("\n--- Final Draft Itinerary ---")

    for day in itinerary.days:

        print(f"\nDay {day.day_number}: {day.title}")

        for activity in day.activities:

            print(
                f"{activity.start_time} - "
                f"{activity.end_time} | "
                f"{activity.name} | "
                f"{activity.estimated_cost} "
                f"{activity.currency}"
            )


if __name__ == "__main__":
    main()
