
from schemas import Activity, DayPlan, Itinerary
from tools.constraint_validator import validate_itinerary
from tools.schedule_optimizer import optimize_itinerary


def main():

    itinerary = Itinerary(
        destination="Bangkok, Thailand",
        start_date="2027-01-08",
        end_date="2027-01-08",
        number_of_travelers=2,
        budget=100,
        currency="USD",
        days=[
            DayPlan(
                day_number=1,
                date="2027-01-08",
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
        ]
    )

    print("--- Test 1: Before Optimization ---")

    result = validate_itinerary(itinerary)
    print(result)

    assert not result["is_valid"]

    print("\n--- Test 2: After Optimization ---")

    optimized = optimize_itinerary(itinerary)
    result = validate_itinerary(optimized)
    print(result)

    assert result["is_valid"]

    print("\n--- Test 3: Budget Exceeded ---")

    over_budget = optimized.model_copy(
        update={"budget": 30}
    )

    result = validate_itinerary(over_budget)
    print(result)

    assert not result["is_valid"]

    print("\nAll tests passed.")


if __name__ == "__main__":
    main()
