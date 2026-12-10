
import os
import json
import requests

from uuid import uuid4
from dotenv import load_dotenv
from schemas import TravelRequest

load_dotenv()

base_url = os.getenv("LANGFLOW_BASE_URL")
api_key = os.getenv("LANGFLOW_API_KEY")
flow_id = os.getenv("PLANNING_FLOW_ID")

if not all([base_url, api_key, flow_id]):
    raise ValueError("Missing Langflow configuration.")

url = f"{base_url}/api/v1/run/{flow_id}?stream=false"

headers = {
    "Content-Type": "application/json",
    "x-api-key": api_key
}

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

payload = {
    "output_type": "chat",
    "input_type": "chat",
    "input_value": travel_request.model_dump_json(),
    "session_id": str(uuid4())
}

print("Sending request to Langflow...")

response = requests.post(
    url,
    json=payload,
    headers=headers,
    timeout=120
)

print("Status code:", response.status_code)

response.raise_for_status()

result = response.json()

print(json.dumps(result, indent=4))
