
from json import JSONDecodeError
from pydantic import ValidationError

from agents import PlanningAgent
from schemas import TravelRequest, Itinerary

from tools.schedule_optimizer import optimize_itinerary
from tools.constraint_validator import validate_itinerary


class PlanningPipeline:

    def __init__(self, max_attempts: int = 2):

        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1.")

        self.planning_agent = PlanningAgent()
        self.max_attempts = max_attempts

    def run(self, travel_request: TravelRequest) -> dict:

        current_request = travel_request.model_copy(deep=True)

        original_requirements = (
            travel_request.additional_requirements or ""
        )

        itinerary = None
        validation = None

        for attempt in range(1, self.max_attempts + 1):

            print(
                f"Planning attempt "
                f"{attempt}/{self.max_attempts}"
            )

            # Step 1: Generate itinerary
            try:

                candidate = (
                    self.planning_agent.generate_itinerary(
                        current_request
                    )
                )

            except (ValidationError, JSONDecodeError) as error:

                print(f"Planning output error: {error}")

                if attempt == self.max_attempts:
                    if itinerary is None:
                        raise
                    break

                current_request = travel_request.model_copy(
                    update={
                        "additional_requirements": (
                            original_requirements
                            + "\n\nCorrect the following output errors:\n"
                            + str(error)
                            + "\nReturn valid JSON matching "
                            + "the required itinerary schema."
                        )
                    }
                )

                continue

            # Step 2: Optimize schedule
            itinerary = optimize_itinerary(candidate)

            # Step 3: Validate itinerary
            validation = validate_itinerary(
                itinerary,
                travel_request
            )

            # Check consistency with the original request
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
                "Planning constraint errors:",
                validation["errors"]
            )

            if attempt < self.max_attempts:

                errors = "\n".join(
                    validation["errors"]
                )

                current_request = travel_request.model_copy(
                    update={
                        "additional_requirements": (
                            original_requirements
                            + "\n\nCorrect the following errors "
                            + "from the previous planning attempt:\n"
                            + errors
                        )
                    }
                )

        # Return the last available draft
        return {
            "success": False,
            "itinerary": itinerary,
            "validation": validation,
            "attempts": self.max_attempts
        }
