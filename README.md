# RailBook AI

A guarded GenAI train-booking demo built with **Groq (`openai/gpt-oss-20b`)**, **Python**, and **Streamlit**. It translates natural-language travel requests (English & Hinglish) into structured search filters, enforces deterministic validation guardrails, filters by departure time window, and requires explicit human-in-the-loop confirmation before completing a mock booking.

> **Demo Scope:** Train schedules, fares, durations, and bookings are hardcoded mock/in-memory data. No real IRCTC API calls or actual ticket bookings are made.
> <img width="930" height="876" alt="image" src="https://github.com/user-attachments/assets/d85e5e59-248a-409f-8591-a6354afb21b1" />


## Features

- **English & Hinglish Intent Extraction:** Parses free-form queries (e.g., *"kal Lucknow se Delhi evening train, cheapest option"*) into strict JSON (`source`, `destination`, `date`, `time_window`, `travel_class`, `preference`) using Groq JSON mode at `temperature=0`.
- **Relative Date Resolution:** Injects runtime `today` and weekday context into the system prompt so phrases like *"this Friday"* or *"tomorrow"* resolve accurately without hardcoding dates.
- **Deterministic Guardrails (`validate()`):** Blocks invalid cities, identical source/destination pairs, missing/past dates, unsupported classes, and invalid time windows before running any search.
- **Time-of-Day Filtering:** Supports `morning` (05:00-11:59), `afternoon` (12:00-16:59), `evening` (17:00-20:59), and `night` (21:00-04:59) filtering with segmented UI pills synced to the extracted intent.
- **Stale-Query Protection & HITL Gate:** Detects when the user edits the search box without re-running search, disables the booking button until refreshed, and keeps every booking behind an explicit confirmation click.
- **Session Booking History:** Tracks confirmed mock bookings in the sidebar with departure period, fare, duration, and timestamp.
- **Evaluation Suite (`evaluate.py`):** Automated test checks verifying core extraction accuracy (`5/5` passing).

## Architecture

User Query (English / Hinglish) -> `parse()` (Groq API `openai/gpt-oss-20b`, `temperature=0`, JSON mode) -> `validate()` (deterministic Python guardrails for cities, date, class, and `time_window`) -> `search()` (mock inventory filter and preference sort for cheapest/fastest) -> Streamlit UI (time-window pills, train cards, and HITL mock confirmation gate).

## Tech Stack

- **LLM Inference:** Groq API (`openai/gpt-oss-20b`)
- **Backend / Guardrails:** Python (`datetime`, `json`, `os`)
- **Frontend:** Streamlit
- **Evaluation:** Python (`evaluate.py`)

## Getting Started

1. **Clone the repository:**
   `git clone https://github.com/lalitjingar90/railbook-ai.git && cd railbook-ai`
2. **Install dependencies:**
   `pip install -r requirements.txt`
3. **Configure your API key:**
   Create a `.env` file (or copy `.env.example`) and add `GROQ_API_KEY=your_groq_api_key_here`. Optionally override the model with `GROQ_MODEL=openai/gpt-oss-20b`.
4. **Run the evaluation suite:**
   `python evaluate.py`
5. **Launch the Streamlit app:**
   `streamlit run app.py`

## Example Prompts

- `Delhi to Jaipur this Friday, cheapest option` — Relative date resolution + price sorting
- `morning train Roorkee to Delhi tomorrow` — Time-window extraction (`morning`)
- `3AC Mumbai to Delhi, 15 January evening` — Class + specific date + time-window combo
- `I want to go to Jaipur` — Guardrail catching missing origin & date

## Roadmap (v2 — Agentic Tatkal Workflow)

- **Bounded Groq Tool-Calling Loop (`max_steps = 4`):** Replace fixed pipeline routing with deterministic tools (`check_tatkal_window`, `search_trains`, `suggest_fallbacks`, `prepare_tatkal_draft`).
- **Tatkal Constraints & Simulate Clock:** Encode IRCTC opening windows (10:00 AM IST AC / 11:00 AM IST Non-AC, 1 day prior), max 4 passengers per PNR, and Aadhaar/OTP readiness checks, paired with a sidebar clock toggle for live demos.
- **Multi-Turn Recovery & Persistence:** Automatically suggest alternate classes or departure windows on `FULL`/`TQWL` results and persist bookings in SQLite.
- **Expanded Evals:** Test tool-selection accuracy, guardrail refusals, and multi-turn edge cases.

## Author

**Lalit Kumar Jingar** — [Linkedin](https://www.linkedin.com/in/lalit-jingar/)


