import requests

from app.config import (
    OLLAMA_URL,
    MODEL_NAME,
    LLM_REQUEST_TIMEOUT
)

# Ollama generate API endpoint
OLLAMA_GENERATE_URL = (
    f"{OLLAMA_URL.rstrip('/')}/api/generate"
)


def ask_llm(prompt: str) -> str:
    """
    Sends a prompt to the local LLM
    and returns the generated response.
    """

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1
        }
    }

    try:
        response = requests.post(
            OLLAMA_GENERATE_URL,
            json=payload,
            timeout=LLM_REQUEST_TIMEOUT
        )

        response.raise_for_status()

        result = response.json()

        return result.get("response", "")

    except requests.exceptions.ConnectionError:
        return "ERROR: Cannot connect to Ollama."

    except requests.exceptions.Timeout:
        return "ERROR: LLM request timed out."

    except requests.exceptions.RequestException as error:
        return f"ERROR: LLM request failed: {error}"