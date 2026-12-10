
import json

from pathlib import Path


DATA_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "destinations"
)


def load_attractions(
    destination: str = "Bangkok"
) -> list[dict]:

    filename = destination.lower().strip().replace(" ", "_")
    file_path = DATA_DIR / f"{filename}.json"

    if not file_path.is_file():
        raise FileNotFoundError(
            f"No dataset available for {destination}."
        )

    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["attractions"]


def search_attractions(
    destination: str = "Bangkok",
    interests: list[str] | None = None,
    max_entrance_fee: float | None = None,
    day_of_week: str | None = None
) -> list[dict]:

    attractions = load_attractions(destination)

    results = []

    for attraction in attractions:

        # Filter by entrance fee (local currency per person)
        if max_entrance_fee is not None:
            fee = attraction.get("entrance_fee")

            if fee is None or fee > max_entrance_fee:
                continue

        # Filter by opening days
        if day_of_week:
            open_days = attraction.get("open_days")

            if open_days is None:
                continue

            if day_of_week.lower() not in [
                day.lower() for day in open_days
            ]:
                continue

        # Filter by interests
        if interests:
            tags = [
                tag.lower()
                for tag in attraction["interests"]
            ]

            matches = any(
                tag in interest.lower()
                or interest.lower() in tag
                for interest in interests
                for tag in tags
            )

            if not matches:
                continue

        results.append(attraction)

    return results


def get_attraction_details(
    attraction_id: str,
    destination: str = "Bangkok"
) -> dict | None:

    attractions = load_attractions(destination)

    for attraction in attractions:

        if (
            attraction["attraction_id"].upper()
            == attraction_id.upper()
        ):
            return attraction

    return None
