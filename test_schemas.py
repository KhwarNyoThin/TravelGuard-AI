from schemas import Activity, DayPlan, Itinerary, Disruption


activity1 = Activity(
    name="Grand Palace",
    category="sightseeing",
    location="Bangkok",
    start_time="09:00",
    end_time="11:30",
    estimated_cost=30,
    currency="USD"
)

activity2 = Activity(
    name="Local Thai Lunch",
    category="food",
    location="Bangkok",
    start_time="12:00",
    end_time="13:00",
    estimated_cost=15,
    currency="USD"
)

day1 = DayPlan(
    day_number=1,
    date="2027-01-08",
    title="Cultural Sightseeing",
    activities=[activity1, activity2]
)

itinerary = Itinerary(
    destination="Bangkok, Thailand",
    start_date="2027-01-08",
    end_date="2027-01-08",
    number_of_travelers=2,
    budget=100,
    currency="USD",
    days=[day1]
)

print("\n--- Itinerary ---")
print(itinerary.model_dump_json(indent=4))

print("\n--- Budget Summary ---")
print("Total cost:", itinerary.total_estimated_cost)
print("Remaining budget:", itinerary.remaining_budget)
print("Within budget:", itinerary.is_within_budget)


disruption = Disruption(
    itinerary_id=itinerary.itinerary_id,
    disruption_type="attraction_closure",
    description="Grand Palace is unexpectedly closed.",
    affected_activity_ids=[activity1.activity_id],
    new_requirements="Find an alternative cultural attraction."
)

print("\n--- Disruption ---")
print(disruption.model_dump_json(indent=4))