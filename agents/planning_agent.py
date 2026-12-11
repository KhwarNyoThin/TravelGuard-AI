
import os

from dotenv import load_dotenv
from agents.langflow_client import LangflowClient
from schemas import TravelRequest, Itinerary
from utils.json_parser import parse_json_response


load_dotenv()


class PlanningAgent:

    def __init__(self):

        self.client = LangflowClient()

        self.flow_id = os.getenv("PLANNING_FLOW_ID")

        if not self.flow_id:
            raise ValueError("PLANNING_FLOW_ID is missing.")

    def generate_itinerary(
        self,
        travel_request: TravelRequest
    ) -> Itinerary:

        response = self.client.run_flow(
            flow_id=self.flow_id,
            input_value=travel_request.model_dump_json()
        )

        itinerary = Itinerary.model_validate(
            parse_json_response(response)
        )

        return itinerary
