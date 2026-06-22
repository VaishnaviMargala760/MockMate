# AI Interview Practice Partner

A conversational AI agent that helps users prepare for job interviews. The app creates a realistic mock interview, asks adaptive follow-up questions, remembers the session context, and generates a final performance report.

The app uses Streamlit for the interface, Google Gemini for interview generation and feedback, and Streamlit session state for short-term conversation memory.

## Features

- Interview setup screen with role and experience level selection
- Custom role support
- One interview question at a time
- Realistic interviewer behavior with follow-up questions
- Session-based memory using Streamlit session state
- Persona-aware handling for confused, efficient, chatty, and unrelated responses
- Agentic status messages while processing
- Final interview report with scores and actionable feedback
- Local fallback questions/report if Gemini free-tier quota is reached during practice
- Restartable interview flow

## Project Structure

```text
ai-interview-agent/
|-- app.py
|-- requirements.txt
|-- .env.example
|-- README.md
|-- agents/
|   |-- interviewer.py
|   |-- evaluator.py
|   `-- prompts.py
|-- utils/
|   `-- memory.py
`-- assets/
```

## Setup Instructions

1. Open the project folder:

```bash
cd ai-interview-agent
```

2. Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

On macOS or Linux:

```bash
python -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Create your environment file:

```bash
copy .env.example .env
```

On macOS or Linux:

```bash
cp .env.example .env
```

5. Add your Gemini API key to `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

6. Run the app:

```bash
streamlit run app.py
```

## How to Use

1. Choose a role and experience level.
2. Select an interview pace and number of questions.
3. Click **Start Interview**.
4. Answer each question in the answer box below the latest interviewer question.
5. Click **Next Question** to continue.
6. Click **Finish Interview** to generate the final report.
7. Click **Restart** to clear the current session and begin again.

## Architecture Explanation

The project separates UI, AI behavior, prompts, and memory:

- `app.py` manages the Streamlit layout, buttons, chat rendering, and interview state transitions.
- `agents/interviewer.py` calls Gemini to generate opening questions, follow-up questions, and redirections.
- `agents/evaluator.py` calls Gemini to create the final structured report.
- `agents/prompts.py` contains reusable prompt templates so behavior can be adjusted without rewriting application logic.
- `agents/fallback.py` provides professional local questions and a basic report when Gemini quota is temporarily unavailable.
- `utils/memory.py` wraps Streamlit session state operations for chat history, selected setup values, reasoning messages, and reset behavior.

## Design Decisions

- **Gemini model**: The assignment originally requested `gemini-1.5-flash`. Google no longer lists that older endpoint in the current Gemini model catalog, so this runnable version uses the supported Flash model `gemini-2.5-flash`.
- **Session state memory**: Streamlit session state keeps the project simple and assignment-friendly while still preserving conversation context during a browser session.
- **One-question flow**: The interviewer prompt explicitly asks for one question at a time to keep the practice focused.
- **Professional presentation**: The interface uses a clean setup flow, visible chat history, progress tracking, and clear action buttons for a placement-ready demo.
- **Persona handling in prompts**: Confused, efficient, chatty, and edge-case users are handled through interviewer instructions. This keeps the response behavior flexible and natural.
- **Separate evaluator agent**: Interviewing and evaluation are separate classes because they have different goals and prompt formats.
- **Graceful configuration errors**: If the API key is missing, the UI explains how to fix the environment setup.
- **Quota fallback**: Free-tier Gemini limits can interrupt demos, so the app has a local fallback mode that keeps the interview experience working.

## Environment Variables

| Variable | Description |
| --- | --- |
| `GEMINI_API_KEY` | Google Gemini API key used by the interviewer and evaluator agents |

## Notes

- The app needs an active internet connection to call Gemini.
- The final report quality improves when the interview includes several detailed candidate answers.
- Do not commit your real `.env` file to version control.
