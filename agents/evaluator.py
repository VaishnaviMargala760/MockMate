"""Gemini-powered final interview evaluator."""

from __future__ import annotations

import os

import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

from agents.prompts import EVALUATION_PROMPT

MODEL_NAME = "gemini-2.5-flash"


class EvaluatorAgent:
    """Creates the final report from the completed interview transcript."""

    def __init__(self) -> None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(MODEL_NAME)

    def generate_report(
        self,
        role: str,
        experience_level: str,
        conversation_history: str,
    ) -> str:
        """Generate a structured scoring report for the user."""
        prompt = EVALUATION_PROMPT.format(
            role=role,
            experience_level=experience_level,
            conversation_history=conversation_history,
        )
        try:
            response = self.model.generate_content(prompt)
            text = getattr(response, "text", "").strip()
            if text:
                return text
        except google_exceptions.ResourceExhausted as exc:
            raise RuntimeError(
                "Gemini quota reached. Continuing with local fallback mode."
            ) from exc
        except google_exceptions.InvalidArgument as exc:
            raise RuntimeError(
                "Gemini rejected the API key. Please check that GEMINI_API_KEY in your .env "
                "file is a valid Google AI Studio API key."
            ) from exc
        except google_exceptions.GoogleAPIError as exc:
            raise RuntimeError(f"Gemini API request failed: {exc}") from exc
        except Exception as exc:
            raise RuntimeError(f"Unexpected Gemini error: {exc}") from exc

        return (
            "Technical Knowledge Score: 0/10\n"
            "Communication Score: 0/10\n"
            "Problem Solving Score: 0/10\n"
            "Confidence Score: 0/10\n\n"
            "Strengths:\n- Not enough information to assess.\n\n"
            "Weaknesses:\n- Not enough interview data was available.\n\n"
            "Suggested Improvements:\n- Try answering more questions before finishing.\n\n"
            "Sample better answer:\nUse a specific situation, action, result, and reflection.\n\n"
            "Overall feedback:\nComplete a longer mock interview for a more useful report."
        )
