
import os
import json

from uuid import uuid4
from agents.langflow_client import LangflowClient
from schemas import TravelRequest, Itinerary, Disruption
from utils.json_parser import parse_json_response


class ReplanningAgent:

    def __init__(self):

        self.client = LangflowClient()
        self.flow_id = os.getenv("REPLANNING_FLOW_ID")

        if not self.flow_id:
            raise ValueError("Missing Replanning Agent flow ID.")

    def replan_itinerary(
        self,
        travel_request: TravelRequest,
        current_itinerary: Itinerary,
        disruption: Disruption,
        correction_instructions: str = ""
    ) -> Itinerary:

        payload = {
            "travel_request": travel_request.model_dump(
                mode="json"
            ),
            "current_itinerary": current_itinerary.model_dump(
                mode="json"
            ),
            "disruption": disruption.model_dump(
                mode="json"
            ),
            "correction_instructions": correction_instructions
        }

        generated_text = self.client.run_flow(
            flow_id=self.flow_id,
            input_value=json.dumps(payload)
        )

        itinerary = Itinerary.model_validate(
            parse_json_response(generated_text)
        )

        # Enforce version information in Python
        itinerary.itinerary_id = str(uuid4())

        itinerary.previous_itinerary_id = (
            current_itinerary.itinerary_id
        )

        itinerary.version = current_itinerary.version + 1
        itinerary.status = "draft"

        return itinerary
