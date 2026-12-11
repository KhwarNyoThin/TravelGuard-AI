
from json import JSONDecodeError
from pydantic import ValidationError

from agents.replanning_agent import ReplanningAgent
from schemas import TravelRequest, Itinerary, Disruption

from tools.schedule_optimizer import optimize_itinerary
from tools.constraint_validator import validate_itinerary


class ReplanningPipeline:

    def __init__(self, max_attempts: int = 2):

        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1.")

        self.replanning_agent = ReplanningAgent()
        self.max_attempts = max_attempts

    def run(
        self,
        travel_request: TravelRequest,
        current_itinerary: Itinerary,
        disruption: Disruption
    ) -> dict:

        if disruption.itinerary_id != current_itinerary.itinerary_id:
            raise ValueError(
                "Disruption does not belong to this itinerary."
            )

        correction_instructions = ""

        itinerary = None
        validation = None

        for attempt in range(1, self.max_attempts + 1):

            print(
                f"Replanning attempt "
                f"{attempt}/{self.max_attempts}"
            )

            # Step 1: Generate revised itinerary
            try:

                candidate = (
                    self.replanning_agent.replan_itinerary(
                        travel_request,
                        current_itinerary,
                        disruption,
                        correction_instructions
                    )
                )

            except (ValidationError, JSONDecodeError) as error:

                print(f"Replanning output error: {error}")

                if attempt == self.max_attempts:
                    if itinerary is None:
                        raise
                    break

                correction_instructions = (
                    "Correct the following output errors:\n"
                    + str(error)
                    + "\nReturn valid JSON matching "
                    + "the required itinerary schema."
                )

                continue

            # Step 2: Optimize schedule
            itinerary = optimize_itinerary(candidate)

            # Step 3: Validate itinerary
            validation = validate_itinerary(
                itinerary,
                travel_request
            )

            # Preserve the original trip constraints
            for field in [
                "destination",
                "start_date",
                "end_date",
                "number_of_travelers",
                "budget",
                "currency"
            ]:

                if getattr(itinerary, field) != getattr(
                    travel_request, field
                ):

                    validation["errors"].append(
                        f"Request mismatch: {field}."
                    )

            # Check whether affected activities remain
            affected_ids = set(
                disruption.affected_activity_ids
            )

            if disruption.disruption_type == "attraction_closure":

                for day in itinerary.days:

                    for activity in day.activities:

                        if activity.activity_id in affected_ids:

                            validation["errors"].append(
                                f"Closed attraction remains: "
                                f"{activity.name}."
                            )

            validation["is_valid"] = not validation["errors"]

            # Step 4: Return valid itinerary
            if validation["is_valid"]:

                return {
                    "success": True,
                    "itinerary": itinerary,
                    "validation": validation,
                    "attempts": attempt
                }

            # Step 5: Prepare correction instructions
            print(
                "Replanning constraint errors:",
                validation["errors"]
            )

            correction_instructions = "\n".join(
                validation["errors"]
            )

        # Return the last available draft
        return {
            "success": False,
            "itinerary": itinerary,
            "validation": validation,
            "attempts": self.max_attempts
        }
