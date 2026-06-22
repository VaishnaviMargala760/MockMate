"""Streamlit app for AI Interview Practice Partner."""

from __future__ import annotations

from dotenv import load_dotenv
import streamlit as st

from agents.evaluator import EvaluatorAgent
from agents.fallback import get_fallback_question, get_fallback_report
from agents.interviewer import InterviewerAgent
from utils.memory import (
    add_message,
    add_reasoning_step,
    clear_reasoning_steps,
    format_conversation_history,
    get_selected_role,
    initialize_session_state,
    reset_interview,
)


load_dotenv()

st.set_page_config(
    page_title="AI Interview Practice Partner",
    layout="wide",
)


def apply_styles() -> None:
    """Add small visual polish while keeping Streamlit's native feel."""
    st.markdown(
        """
        <style>
        .main .block-container {
            max-width: 1040px;
            padding-top: 2rem;
        }
        .page-header {
            margin-bottom: 1.35rem;
            padding-bottom: 1rem;
            border-bottom: 1px solid rgba(148, 163, 184, 0.2);
        }
        .page-header h1 {
            margin: 0;
            font-size: 2.15rem;
            line-height: 1.15;
        }
        .page-header p {
            margin: 0.5rem 0 0 0;
            color: #cbd5e1;
            font-size: 1rem;
        }
        .status-box {
            border-left: 4px solid #54d6b0;
            border-top: 1px solid rgba(84, 214, 176, 0.18);
            border-right: 1px solid rgba(84, 214, 176, 0.18);
            border-bottom: 1px solid rgba(84, 214, 176, 0.18);
            background: #101c1a;
            padding: 0.75rem 1rem;
            border-radius: 0.35rem;
            margin-bottom: 0.75rem;
            color: #d7fff3;
        }
        .practice-tip {
            border: 1px solid rgba(245, 158, 11, 0.28);
            border-radius: 0.5rem;
            padding: 0.85rem 1rem;
            background: #211b10;
            color: #fdecc8;
            margin: 0.75rem 0 1rem 0;
        }
        div[data-testid="stTextArea"] textarea {
            border-radius: 0.5rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    """Render a compact professional app header."""
    st.markdown(
        """
        <div class="page-header">
            <h1>AI Interview Practice Partner</h1>
            <p>A conversational AI agent for realistic interview practice, adaptive follow-ups, memory, and final feedback.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_setup() -> None:
    """Render role, level, and interview preference controls."""
    st.subheader("Interview Setup")

    col1, col2 = st.columns(2)
    with col1:
        st.selectbox(
            "Role",
            ["Software Engineer", "Data Scientist", "Sales Associate", "Custom Role"],
            key="role",
            disabled=st.session_state.interview_started,
        )
        if st.session_state.role == "Custom Role":
            st.text_input(
                "Custom role",
                placeholder="Example: Product Manager",
                key="custom_role",
                disabled=st.session_state.interview_started,
            )

    with col2:
        st.selectbox(
            "Experience level",
            ["Fresher", "1-3 years", "3+ years"],
            key="experience_level",
            disabled=st.session_state.interview_started,
        )
        st.selectbox(
            "Interview pace",
            ["Balanced", "Quick and concise", "Coaching with hints"],
            key="interview_mode",
            disabled=st.session_state.interview_started,
        )
        st.slider(
            "Number of questions",
            min_value=3,
            max_value=10,
            key="max_questions",
            disabled=st.session_state.interview_started,
        )
def render_reasoning_steps() -> None:
    """Show agentic intermediate messages before the final interviewer response."""
    for step in st.session_state.pending_reasoning:
        st.markdown(f'<div class="status-box">{step}</div>', unsafe_allow_html=True)
    clear_reasoning_steps()


def render_chat_history() -> None:
    """Display the full chat transcript."""
    st.subheader("Interview Chat")
    progress = min(
        st.session_state.question_count / max(st.session_state.max_questions, 1),
        1,
    )
    st.progress(progress, text=f"Progress: {st.session_state.question_count}/{st.session_state.max_questions} questions")

    if not st.session_state.messages:
        st.info("Set up the interview and click Start Interview.")
        return

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def render_answer_form() -> None:
    """Render the candidate answer box directly below the latest question."""
    if st.session_state.interview_started and not st.session_state.interview_finished:
        st.markdown(
            '<div class="practice-tip">Tip: Try answering with Situation, Action, Result, and one lesson learned.</div>',
            unsafe_allow_html=True,
        )
        with st.form("answer_form", clear_on_submit=True):
            answer = st.text_area(
                "Your answer",
                placeholder="Type your interview answer here...",
                height=130,
            )
            submitted = st.form_submit_button("Next Question", use_container_width=True)
            if submitted:
                submit_answer(answer)


def create_interviewer() -> InterviewerAgent | None:
    """Create the interviewer and show configuration errors in the UI."""
    try:
        return InterviewerAgent()
    except ValueError as exc:
        st.error(str(exc))
        st.info("Copy `.env.example` to `.env`, add your Gemini API key, then restart Streamlit.")
        return None


def create_evaluator() -> EvaluatorAgent | None:
    """Create the evaluator and show configuration errors in the UI."""
    try:
        return EvaluatorAgent()
    except ValueError as exc:
        st.error(str(exc))
        return None


def start_interview() -> None:
    """Begin a new interview with a Gemini-generated opening question."""
    if st.session_state.role == "Custom Role" and not st.session_state.custom_role.strip():
        st.warning("Please enter a custom role before starting.")
        return

    interviewer = create_interviewer()
    if interviewer is None:
        return

    role = get_selected_role()
    add_reasoning_step("Preparing your interview room...")
    add_reasoning_step("Matching the opening question to your role and experience...")
    try:
        question = interviewer.start_interview(
            role=role,
            experience_level=st.session_state.experience_level,
            interview_mode=st.session_state.interview_mode,
            max_questions=st.session_state.max_questions,
        )
    except RuntimeError as exc:
        if "quota" not in str(exc).lower():
            st.error(str(exc))
            return
        question = get_fallback_question(
            role,
            1,
            st.session_state.max_questions,
        )
        st.warning("Gemini quota reached. Using local fallback questions for this session.")
    st.session_state.interview_started = True
    st.session_state.interview_finished = False
    st.session_state.question_count = 1
    add_message("assistant", question)


def submit_answer(answer: str) -> None:
    """Store the candidate answer and ask Gemini for the next interviewer turn."""
    cleaned_answer = answer.strip()
    if not cleaned_answer:
        st.warning("Please type an answer before requesting the next question.")
        return

    add_message("user", cleaned_answer)
    interviewer = create_interviewer()
    if interviewer is None:
        return

    add_reasoning_step("Analyzing your previous response...")
    add_reasoning_step("Checking clarity, relevance, depth, and confidence signals...")
    add_reasoning_step("Choosing the next best interview move...")

    st.session_state.question_count += 1
    if st.session_state.question_count > st.session_state.max_questions:
        add_message(
            "assistant",
            "That completes the planned question set. Please click Finish Interview so I can generate your detailed report.",
        )
        return

    try:
        next_question = interviewer.next_question(
            role=get_selected_role(),
            experience_level=st.session_state.experience_level,
            interview_mode=st.session_state.interview_mode,
            question_number=st.session_state.question_count,
            max_questions=st.session_state.max_questions,
            conversation_history=format_conversation_history(),
            latest_answer=cleaned_answer,
        )
    except RuntimeError as exc:
        if "quota" not in str(exc).lower():
            st.error(str(exc))
            return
        next_question = get_fallback_question(
            get_selected_role(),
            st.session_state.question_count,
            st.session_state.max_questions,
        )
        st.warning("Gemini quota reached. Using a local fallback question.")
    add_message("assistant", next_question)


def finish_interview() -> None:
    """Generate the final evaluation report and lock the interview."""
    evaluator = create_evaluator()
    if evaluator is None:
        return

    add_reasoning_step("Reviewing the full interview transcript...")
    add_reasoning_step("Scoring technical knowledge, communication, problem solving, and confidence...")
    add_reasoning_step("Preparing detailed feedback report...")

    try:
        st.session_state.final_report = evaluator.generate_report(
            role=get_selected_role(),
            experience_level=st.session_state.experience_level,
            conversation_history=format_conversation_history(max_messages=40),
        )
    except RuntimeError as exc:
        if "quota" not in str(exc).lower():
            st.error(str(exc))
            return
        st.session_state.final_report = get_fallback_report(
            format_conversation_history(max_messages=40),
        )
        st.warning("Gemini quota reached. Generated a local fallback report.")
    st.session_state.interview_finished = True


def render_controls() -> None:
    """Render primary action buttons and answer input."""
    start_col, finish_col, restart_col = st.columns([1, 1, 1])

    with start_col:
        st.button(
            "Start Interview",
            type="primary",
            disabled=st.session_state.interview_started,
            use_container_width=True,
            on_click=start_interview,
        )

    with finish_col:
        st.button(
            "Finish Interview",
            disabled=not st.session_state.interview_started or st.session_state.interview_finished,
            use_container_width=True,
            on_click=finish_interview,
        )

    with restart_col:
        st.button("Restart", use_container_width=True, on_click=reset_interview)


def render_report() -> None:
    """Display the final report after the interview is finished."""
    if st.session_state.final_report:
        st.subheader("Final Interview Report")
        st.markdown(st.session_state.final_report)


def render_sidebar_summary() -> None:
    """Show current interview state in the sidebar."""
    with st.sidebar:
        st.header("Interview State")
        st.write(f"Role: **{get_selected_role()}**")
        st.write(f"Experience: **{st.session_state.experience_level}**")
        st.write(f"Pace: **{st.session_state.interview_mode}**")
        st.write(
            f"Questions asked: **{st.session_state.question_count}/{st.session_state.max_questions}**"
        )
        if st.session_state.interview_finished:
            st.success("Interview finished")
        elif st.session_state.interview_started:
            st.info("Interview in progress")
        else:
            st.warning("Not started")


def main() -> None:
    """Run the Streamlit application."""
    initialize_session_state()
    apply_styles()

    render_header()

    render_sidebar_summary()
    render_setup()
    render_controls()
    render_reasoning_steps()
    render_chat_history()
    render_answer_form()
    render_report()


if __name__ == "__main__":
    main()
