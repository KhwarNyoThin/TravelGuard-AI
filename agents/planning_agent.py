
import os

from agents.langflow_client import LangflowClient
from schemas import TravelRequest, Itinerary


class PlanningAgent:

    def __init__(self):

        self.client = LangflowClient()

        self.flow_id = os.getenv("PLANNING_FLOW_ID")

        if not self.flow_id:
            raise ValueError("Missing Planning Agent flow ID.")

    def generate_itinerary(
        self,
        travel_request: TravelRequest
    ) -> Itinerary:

        input_json = travel_request.model_dump_json()

        generated_text = self.client.run_flow(
            flow_id=self.flow_id,
            input_value=input_json
        )

        itinerary = Itinerary.model_validate_json(
            generated_text
        )

        return itinerary
