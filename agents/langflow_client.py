
import os
import time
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

        # Retry temporary server errors
        max_attempts = 3

        for attempt in range(max_attempts):

            try:

                response = requests.post(
                    url,
                    headers=headers,
                    params={"stream": "false"},
                    json=payload,
                    timeout=120
                )

                response.raise_for_status()

                break

            except (
                requests.exceptions.Timeout,
                requests.exceptions.ConnectionError,
                requests.exceptions.HTTPError
            ) as error:

                status_code = (
                    error.response.status_code
                    if error.response is not None
                    else None
                )

                retryable = status_code in (
                    None, 429, 500, 502, 503, 504
                )

                print(
                    f"Langflow attempt "
                    f"{attempt + 1}/{max_attempts}: {error}"
                )

                if error.response is not None:
                    print(error.response.text[:2000])

                if not retryable or attempt == max_attempts - 1:
                    raise

                time.sleep(2 ** attempt)

        # Extract the successful response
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
