
import os
import requests

from uuid import uuid4
from dotenv import load_dotenv

load_dotenv()


class LangflowClient:

    def __init__(self):

        self.base_url = os.getenv(
            "LANGFLOW_BASE_URL",
            "http://127.0.0.1:7860"
        ).rstrip("/")

        self.api_key = os.getenv("LANGFLOW_API_KEY")

        if not self.api_key:
            raise ValueError("Missing Langflow API key.")

    def run_flow(
        self,
        flow_id: str,
        input_value: str,
        session_id: str | None = None
    ) -> str:

        url = f"{self.base_url}/api/v1/run/{flow_id}"

        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key
        }

        payload = {
            "input_type": "chat",
            "output_type": "chat",
            "input_value": input_value,
            "session_id": session_id or str(uuid4())
        }

        response = requests.post(
            url,
            params={"stream": "false"},
            headers=headers,
            json=payload,
            timeout=120
        )

        if not response.ok:
            print("\n--- Langflow API Error ---")
            print("Status code:", response.status_code)
            print("Response:", response.text)

        response.raise_for_status()

        result = response.json()

        try:
            message = (
                result["outputs"][0]["outputs"][0]
                ["results"]["message"]
            )

            if message.get("error"):
                raise RuntimeError(
                    "Langflow reported an execution error."
                )

            generated_text = message["text"]

        except (KeyError, IndexError, TypeError) as error:
            raise RuntimeError(
                "Unexpected Langflow response format."
            ) from error

        if not isinstance(generated_text, str):
            raise RuntimeError(
                "Langflow did not return a text response."
            )

        return generated_text
