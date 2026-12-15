"""Core agent logic: prompt loading, model call, and JSON-safe fallback handling."""
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ValidationError

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

class GeographyResult(BaseModel):
    question: str
    answer: str | None
    country: str | None
    category: Literal[
        "capital_city", "continent", "country_fact", "out_of_scope", "unknown"
    ]
    success: bool
    message: str

def fallback_result(question: str, message: str, category: str = "unknown") -> dict:
    """Return a predictable object when input, configuration, or API fails."""
    return GeographyResult(
        question=question,
        answer=None,
        country=None,
        category=category,
        success=False,
        message=message,
    ).model_dump()

def validate_result(data: dict) -> dict:
    """Validate required fields and types before returning data to the user."""
    return GeographyResult.model_validate(data).model_dump()

class GeographyAgent:
    def __init__(self):
        prompt_path = BASE_DIR / "system_prompt.txt"
        self.system_prompt = prompt_path.read_text(encoding="utf-8")
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None

    def answer(self, question: str) -> dict:
        question = (question or "").strip()

        if not question:
            return fallback_result(question, "Please enter a geography question.")
        if len(question) > 500:
            return fallback_result(question, "Question is too long. Keep it under 500 characters.")
        if self.client is None:
            return fallback_result(
                question,
                "API key is missing. Add OPENAI_API_KEY to your .env file, then try again."
            )

        try:
            response = self.client.responses.parse(
                model=self.model,
                input=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": question},
                ],
                text_format=GeographyResult,
            )
            parsed = response.output_parsed
            if parsed is None:
                return fallback_result(
                    question,
                    "The model did not return a complete structured answer."
                )
            result = validate_result(parsed.model_dump())
            # Keep the original user question in the result.
            result["question"] = question
            return result

        except (ValidationError, ValueError):
            return fallback_result(question, "The response failed JSON validation.")
        except Exception as exc:
            # Do not expose API keys, request headers, or raw exception details.
            return fallback_result(
                question,
                f"Unable to contact the AI service ({type(exc).__name__}). Check your connection and API settings."
            )
