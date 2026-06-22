"""Streamlit session-state helpers for interview memory."""

from __future__ import annotations

from typing import Any

import streamlit as st


DEFAULT_STATE: dict[str, Any] = {
    "interview_started": False,
    "interview_finished": False,
    "role": "Software Engineer",
    "custom_role": "",
    "experience_level": "Fresher",
    "interview_mode": "Balanced",
    "max_questions": 5,
    "messages": [],
    "question_count": 0,
    "pending_reasoning": [],
    "final_report": "",
}


def initialize_session_state() -> None:
    """Create all expected session keys once so the UI can read them safely."""
    for key, value in DEFAULT_STATE.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, list) else value


def reset_interview() -> None:
    """Reset interview-specific state while keeping the page loaded."""
    for key, value in DEFAULT_STATE.items():
        st.session_state[key] = value.copy() if isinstance(value, list) else value


def add_message(role: str, content: str) -> None:
    """Append one visible chat message to memory."""
    st.session_state.messages.append({"role": role, "content": content})


def add_reasoning_step(message: str) -> None:
    """Store an intermediate agentic status message for the next render."""
    st.session_state.pending_reasoning.append(message)


def clear_reasoning_steps() -> None:
    """Remove intermediate status messages after they have been displayed."""
    st.session_state.pending_reasoning = []


def get_selected_role() -> str:
    """Return the custom role when selected, otherwise the dropdown role."""
    if st.session_state.role == "Custom Role":
        custom = st.session_state.custom_role.strip()
        return custom or "Custom Role"
    return st.session_state.role


def format_conversation_history(max_messages: int = 14) -> str:
    """Convert recent chat turns into compact text for Gemini context."""
    recent_messages = st.session_state.messages[-max_messages:]
    if not recent_messages:
        return "No conversation yet."

    lines = []
    for message in recent_messages:
        speaker = "Interviewer" if message["role"] == "assistant" else "Candidate"
        lines.append(f"{speaker}: {message['content']}")
    return "\n".join(lines)
