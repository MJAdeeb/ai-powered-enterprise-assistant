
import os
import ollama
from google import genai

from config.settings import (
    LLM_PROVIDER,
    OLLAMA_MODEL,
    GEMINI_MODEL
)

# Initialize Gemini only when selected
gemini_client = None

if LLM_PROVIDER == "gemini":
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not found in .env")

    gemini_client = genai.Client(api_key=GEMINI_API_KEY)


def generate_response(prompt: str) -> str:
    """Generate a response using the configured LLM provider."""

    if LLM_PROVIDER == "ollama":
        response = ollama.chat(
            model=OLLAMA_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        return response.message.content

    elif LLM_PROVIDER == "gemini":
        response = gemini_client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text

    raise ValueError(f"Unsupported LLM provider: {LLM_PROVIDER}")
