
from agents import PlanningAgent
from schemas import TravelRequest


def main():

    travel_request = TravelRequest(
        destination="Bangkok, Thailand",
        start_date="2027-01-08",
        end_date="2027-01-08",
        number_of_travelers=2,
        budget=100,
        currency="USD",
        interests=[
            "cultural attractions",
            "local food",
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

    agent = PlanningAgent()

    print("Generating itinerary...")

    itinerary = agent.generate_itinerary(travel_request)

    print("\n--- Itinerary Summary ---")
    print("ID:", itinerary.itinerary_id)
    print("Destination:", itinerary.destination)
    print("Travelers:", itinerary.number_of_travelers)
    print("Days:", len(itinerary.days))
    print("Status:", itinerary.status)

    print("\n--- Budget Summary ---")
    print("Budget:", itinerary.budget)
    print("Total cost:", itinerary.total_estimated_cost)
    print("Remaining budget:", itinerary.remaining_budget)
    print("Within budget:", itinerary.is_within_budget)

    print("\n--- Daily Schedule ---")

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
