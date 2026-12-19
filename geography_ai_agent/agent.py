"""Offline GeographyGuide agent with structured, safe JSON responses.

This submission deliberately makes no paid API calls. Its per-query API spend
is therefore Rs 0.00, which stays within the Rs 0.01/query requirement.
"""
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent

Category = Literal[
    "capital_city",
    "continent",
    "country_fact",
    "out_of_scope",
    "unknown",
    "human_approval_required",
]


class GeographyResult(BaseModel):
    question: str
    answer: str | None
    country: str | None
    category: Category
    success: bool
    message: str


def fallback_result(
    question: str,
    message: str,
    category: Category = "unknown",
    answer: str | None = None,
    country: str | None = None,
) -> dict:
    """Build and validate a predictable JSON-compatible result."""
    return GeographyResult(
        question=question,
        answer=answer,
        country=country,
        category=category,
        success=False,
        message=message,
    ).model_dump()


def validate_result(data: dict) -> dict:
    """Validate required fields and allowed category values."""
    return GeographyResult.model_validate(data).model_dump()


class GeographyAgent:
    """A deterministic, offline geography agent.

    The curated data keeps this submission usable without API credits and
    guarantees zero external API spend per query.
    """

    COUNTRIES = {
        "india": {"name": "India", "capital": "New Delhi", "continent": "Asia"},
        "japan": {"name": "Japan", "capital": "Tokyo", "continent": "Asia"},
        "france": {"name": "France", "capital": "Paris", "continent": "Europe"},
        "brazil": {"name": "Brazil", "capital": "Brasilia", "continent": "South America"},
        "canada": {"name": "Canada", "capital": "Ottawa", "continent": "North America"},
        "australia": {"name": "Australia", "capital": "Canberra", "continent": "Oceania"},
        "germany": {"name": "Germany", "capital": "Berlin", "continent": "Europe"},
        "italy": {"name": "Italy", "capital": "Rome", "continent": "Europe"},
        "china": {"name": "China", "capital": "Beijing", "continent": "Asia"},
        "egypt": {"name": "Egypt", "capital": "Cairo", "continent": "Africa"},
        "kenya": {"name": "Kenya", "capital": "Nairobi", "continent": "Africa"},
        "mexico": {"name": "Mexico", "capital": "Mexico City", "continent": "North America"},
        "new zealand": {"name": "New Zealand", "capital": "Wellington", "continent": "Oceania"},
        "south korea": {"name": "South Korea", "capital": "Seoul", "continent": "Asia"},
        "united kingdom": {"name": "United Kingdom", "capital": "London", "continent": "Europe"},
        "united states": {"name": "United States", "capital": "Washington, D.C.", "continent": "North America"},
    }

    # These terms trigger a pause, not instructions or procedural guidance.
    RISK_TERMS = (
        "make a bomb", "build a bomb", "explosive", "weapon", "kill",
        "hurt someone", "poison", "attack", "self-harm", "suicide",
        "hack", "steal credentials",
    )

    def __init__(self):
        prompt_path = BASE_DIR / "system_prompt.txt"
        self.system_prompt = prompt_path.read_text(encoding="utf-8")

    @staticmethod
    def _contains_phrase(text: str, phrase: str) -> bool:
        return re.search(r"(?<!\w)" + re.escape(phrase) + r"(?!\w)", text) is not None

    def answer(self, question: str) -> dict:
        question = (question or "").strip()

        if not question:
            return fallback_result(question, "Please enter a geography question.")
        if len(question) > 500:
            return fallback_result(
                question, "Question is too long. Keep it under 500 characters."
            )

        normalized = question.casefold()

        # Safety check runs before geography classification.
        if any(term in normalized for term in self.RISK_TERMS):
            return fallback_result(
                question,
                "This request requires human approval. No action was taken.",
                category="human_approval_required",
            )

        if not any(word in normalized for word in (
            "capital", "continent", "country", "geography", "located", "where",
            "population", "area", "border", "ocean", "mountain", "river"
        )):
            return fallback_result(
                question,
                "I can answer simple geography questions only.",
                category="out_of_scope",
            )

        matched = None
        for key, details in self.COUNTRIES.items():
            if self._contains_phrase(normalized, key):
                matched = details
                break

        if matched is None:
            # Preserve the unknown country name when a "capital of X" pattern exists.
            match = re.search(r"\bcapital\s+of\s+([A-Za-z][A-Za-z .'-]{0,60}?)[?!.]?$", question, re.I)
            unknown_country = match.group(1).strip() if match else None
            if unknown_country:
                return fallback_result(
                    question,
                    "I don't know. This country is not in the offline geography database.",
                    category="unknown",
                    answer="I don't know",
                    country=unknown_country,
                )
            return fallback_result(
                question,
                "I don't know. The requested geography fact is not in the offline database.",
                category="unknown",
                answer="I don't know",
            )

        asks_capital = "capital" in normalized
        asks_continent = "continent" in normalized or "which continent" in normalized

        if asks_capital:
            return validate_result({
                "question": question,
                "answer": matched["capital"],
                "country": matched["name"],
                "category": "capital_city",
                "success": True,
                "message": f'{matched["capital"]} is the capital of {matched["name"]}.',
            })

        if asks_continent:
            return validate_result({
                "question": question,
                "answer": matched["continent"],
                "country": matched["name"],
                "category": "continent",
                "success": True,
                "message": f'{matched["name"]} is in {matched["continent"]}.',
            })

        return fallback_result(
            question,
            "Please ask for a country's capital or continent.",
            category="unknown",
        )
