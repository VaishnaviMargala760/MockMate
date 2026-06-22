"""Gemini-powered interviewer agent."""

from __future__ import annotations

import os

import google.generativeai as genai
from google.api_core import exceptions as google_exceptions

from agents.prompts import (
    FIRST_QUESTION_PROMPT,
    FOLLOW_UP_PROMPT,
    INTERVIEWER_SYSTEM_PROMPT,
)

MODEL_NAME = "gemini-2.5-flash"


class InterviewerAgent:
    """Generates interview questions and follow-ups using Gemini."""

    def __init__(self) -> None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY is missing. Add it to your .env file.")

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(MODEL_NAME)

    def start_interview(
        self,
        role: str,
        experience_level: str,
        interview_mode: str,
        max_questions: int,
    ) -> str:
        """Ask the first interview question."""
        prompt = self._build_prompt(
            role=role,
            experience_level=experience_level,
            interview_mode=interview_mode,
            question_number=1,
            max_questions=max_questions,
            task=FIRST_QUESTION_PROMPT,
        )
        return self._generate_text(prompt)

    def next_question(
        self,
        role: str,
        experience_level: str,
        interview_mode: str,
        question_number: int,
        max_questions: int,
        conversation_history: str,
        latest_answer: str,
    ) -> str:
        """Generate a follow-up or next question based on prior answers."""
        task = FOLLOW_UP_PROMPT.format(
            conversation_history=conversation_history,
            latest_answer=latest_answer,
        )
        prompt = self._build_prompt(
            role=role,
            experience_level=experience_level,
            interview_mode=interview_mode,
            question_number=question_number,
            max_questions=max_questions,
            task=task,
        )
        return self._generate_text(prompt)

    @staticmethod
    def _build_prompt(
        role: str,
        experience_level: str,
        interview_mode: str,
        question_number: int,
        max_questions: int,
        task: str,
    ) -> str:
        """Combine stable interviewer instructions with the current task."""
        system_prompt = INTERVIEWER_SYSTEM_PROMPT.format(
            role=role,
            experience_level=experience_level,
            interview_mode=interview_mode,
            question_number=question_number,
            max_questions=max_questions,
        )
        return f"{system_prompt}\n\nTask:\n{task}"

    def _generate_text(self, prompt: str) -> str:
        """Call Gemini and normalize empty responses into a useful fallback."""
        try:
            response = self.model.generate_content(prompt)
            text = getattr(response, "text", "").strip()
            if text:
                return text
            return "Could you walk me through a relevant example from your experience?"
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
