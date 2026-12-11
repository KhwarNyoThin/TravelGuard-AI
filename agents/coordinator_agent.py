
import os
import json
import re

from dotenv import load_dotenv

from agents.langflow_client import LangflowClient
from schemas.coordinator import CoordinatorResponse
from schemas import TravelRequest, Itinerary
from utils.json_parser import parse_json_response

load_dotenv()


class CoordinatorAgent:

    def __init__(self):

        self.client = LangflowClient()

        self.flow_id = os.getenv("COORDINATOR_FLOW_ID")

        if not self.flow_id:
            raise ValueError("COORDINATOR_FLOW_ID is missing.")


    def process_request(
        self,
        user_input: str,
        current_itinerary: Itinerary | None = None,
        travel_request: TravelRequest | None = None,
        chat_history: list[dict] | None = None
    ) -> CoordinatorResponse:

        payload = {
            "user_input": user_input,

            "chat_history": chat_history or [],

            "travel_request": (
                travel_request.model_dump(mode="json")
                if travel_request is not None
                else None
            ),

            "current_itinerary": (
                current_itinerary.model_dump(mode="json")
                if current_itinerary is not None
                else None
            )
        }

        response = self.client.run_flow(
            self.flow_id,
            json.dumps(payload, ensure_ascii=False)
        )

        response = response.strip()

        # Remove Markdown code fences
        response = re.sub(
            r"^`{1,3}(?:json)?\s*",
            "",
            response,
            flags=re.IGNORECASE
        )

        response = re.sub(
            r"\s*`{1,3}$",
            "",
            response
        )

        # return CoordinatorResponse.model_validate_json(
        #     response.strip()
        # )

        return CoordinatorResponse.model_validate(
            parse_json_response(response)
        )
