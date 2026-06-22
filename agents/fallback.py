"""Local fallback responses when Gemini quota is unavailable."""

from __future__ import annotations


ROLE_QUESTIONS: dict[str, list[str]] = {
    "Software Engineer": [
        "Imagine our checkout page is loading slowly for some users. How would you investigate and fix it?",
        "Tell me about a project where you made a technical tradeoff. What did you choose, and why?",
        "Explain a data structure or algorithm you used in a project, but explain it as if I am a product manager.",
        "A teammate submits code that works but is hard to maintain. How would you handle the review?",
        "You have two days to learn a new framework for a feature. How would you plan the work?",
    ],
    "Data Scientist": [
        "A business team says sales are dropping, but the data is messy. How would you investigate?",
        "Tell me about a data project from question to insight. What changed because of your work?",
        "How would you explain overfitting to a manager who has never studied machine learning?",
        "A model has high accuracy but performs poorly for one customer segment. What would you check?",
        "How would you present a model recommendation if the result is useful but uncertain?",
    ],
    "Sales Associate": [
        "A customer walks in unsure of what they need. How would you start the conversation?",
        "Tell me about a time you turned a hesitant customer into a confident buyer.",
        "A customer says, 'I can get this cheaper somewhere else.' What would you say next?",
        "How do you balance being persuasive with respecting the customer's decision?",
        "It has been a slow sales day. How would you keep your energy and focus high?",
    ],
}

GENERIC_QUESTIONS = [
    "Give me your strongest 60-second introduction for this role.",
    "Tell me about a recent challenge where your first approach did not work.",
    "What is one strength you can prove with a real example?",
    "Tell me about feedback that changed how you work.",
    "If selected, what would you try to prove in your first 30 days?",
]


def get_fallback_question(
    role: str,
    question_number: int,
    max_questions: int,
) -> str:
    """Return a deterministic local interview question."""
    if question_number > max_questions:
        return (
            "That completes the planned question set. Please click Finish Interview "
            "so I can generate your report."
        )

    questions = ROLE_QUESTIONS.get(role, GENERIC_QUESTIONS)
    index = (question_number - 1) % len(questions)
    return questions[index]


def get_fallback_report(conversation_history: str) -> str:
    """Create a simple local report when Gemini quota is unavailable."""
    answer_count = conversation_history.count("Candidate:")
    base_score = 6 if answer_count >= 3 else 5

    return f"""Technical Knowledge Score: {base_score}/10
Communication Score: {base_score}/10
Problem Solving Score: {base_score}/10
Confidence Score: {base_score}/10

Strengths:
- You completed a mock interview flow and responded to the interviewer prompts.
- Your answers provide a starting point for interview practice.
- You are building familiarity with answering under interview pressure.

Weaknesses:
- The local fallback report cannot deeply analyze every answer like Gemini can.
- Some answers may need more structure, examples, and measurable outcomes.
- Watch for answers that describe responsibilities but not impact.

Suggested Improvements:
- Use the STAR method: Situation, Task, Action, Result.
- Add specific project details, tools used, decisions made, and outcomes.
- Practice answering in 60 to 90 seconds with a clear beginning, middle, and end.
- End each answer with what you learned or how you would improve next time.

Sample better answer:
In my recent project, the problem was specific and measurable. I compared two approaches, chose one because it reduced risk, implemented it with clear checkpoints, measured the outcome, and learned one improvement I would apply next time.

Overall feedback:
This practice session is positioned for a serious recruitment process. Gemini quota was unavailable, so this report was generated locally. For the best AI evaluation, try again after the quota resets or use a billing-enabled Google project."""
