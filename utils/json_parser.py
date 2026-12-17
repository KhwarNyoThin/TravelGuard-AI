
import json
import re


def parse_json_response(response: str) -> dict:

    response = response.strip()

    # Remove Markdown opening fences
    response = re.sub(
        r"^`{1,3}(?:json)?\s*",
        "",
        response,
        flags=re.IGNORECASE
    )

    # Remove Markdown closing fences
    response = re.sub(
        r"\s*`{1,3}$",
        "",
        response
    )

    data = json.loads(response.strip())

    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object.")

    return data
