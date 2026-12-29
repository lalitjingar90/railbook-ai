from datetime import date, datetime
import streamlit as st
from agent import parse, search, validate

# --- Page Config ---
st.set_page_config(
    page_title="RailBook AI — Booking Agent Demo",
    page_icon="🚆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom Styling ---
st.markdown(
    """
    <style>
    .block-container { padding-top: 1.8rem; padding-bottom: 2rem; max-width: 1120px; }
    .hero-title { font-size: 2rem; font-weight: 700; margin-bottom: 0.2rem; }
    .hero-sub { color: #9ca3af; font-size: 0.95rem; margin-bottom: 1.4rem; }
    .train-card {
        border: 1px solid #2e3440;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin-bottom: 0.75rem;
        background: #161b22;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .train-card.selected {
        border: 1.5px solid #3b82f6;
        background: #172033;
    }
    .train-name { font-size: 1.05rem; font-weight: 600; color: #f3f4f6; }
    .train-meta { font-size: 0.85rem; color: #9ca3af; margin-top: 0.2rem; }
    .train-price { font-size: 1.2rem; font-weight: 700; color: #60a5fa; text-align: right; }
    .badge {
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        background: #1f2937;
        color: #d1d5db;
        margin-right: 6px;
        border: 1px solid #374151;
    }
    .ticket-box {
        border: 1px dashed #22c55e;
        background: rgba(34, 197, 94, 0.08);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin-top: 0.8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Session State ---
for key, default in [
    ("query_input", "Delhi to Jaipur this Friday, cheapest option"),
    ("last_query", None),
    ("parsed", None),
    ("problems", []),
    ("selected_idx", 0),
    ("time_filter", "all"),
    ("bookings", []),
]:
    if key not in st.session_state:
        st.session_state[key] = default


def run_search(query_text: str):
    q = query_text.strip()
    if not q:
        st.warning("Enter a travel request first.")
        return

    today = date.today()
    with st.spinner("Understanding your request..."):
        try:
            parsed = parse(q, today=today)
        except Exception as exc:
            parsed = {"error": str(exc)}

    st.session_state.last_query = q
    st.session_state.parsed = parsed
    st.session_state.selected_idx = 0

    if isinstance(parsed, dict) and not parsed.get("error"):
        problems = validate(parsed, today=today)
        st.session_state.problems = problems
        extracted_window = parsed.get("time_window")
        st.session_state.time_filter = (
            extracted_window if extracted_window in ("morning", "afternoon", "evening", "night") else "all"
        )
    else:
        st.session_state.problems = []
        st.session_state.time_filter = "all"


def clear_all():
    st.session_state.last_query = None
    st.session_state.parsed = None
    st.session_state.problems = []
    st.session_state.selected_idx = 0
    st.session_state.time_filter = "all"
    st.session_state.query_input = ""


# --- Sidebar: Session History & Demo Info ---
with st.sidebar:
    st.markdown("### Session Bookings")
    if not st.session_state.bookings:
        st.caption("No mock bookings yet in this session.")
    else:
        for b in reversed(st.session_state.bookings):
            st.markdown(
                f"""
                <div style="border:1px solid #2e3440; border-radius:10px; padding:10px; margin-bottom:8px; background:#161b22;">
                    <div style="font-weight:600; font-size:0.9rem;">{b['train']} ({b['travel_class']})</div>
                    <div style="font-size:0.8rem; color:#9ca3af;">{b['source']} → {b['destination']}</div>
                    <div style="font-size:0.8rem; color:#9ca3af;">{b['date']} • {b['departure']} ({b['period']})</div>
                    <div style="font-size:0.8rem; color:#9ca3af;">Rs {b['fare_inr']} • {b['hours']} h</div>
                    <div style="font-size:0.72rem; color:#6b7280; margin-top:4px;">Booked at {b['time']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    st.divider()
    st.markdown("### Demo Scope")
    st.caption(
        "• Groq extraction + deterministic `validate()` guardrails.\n"
        "• Trains, departures, fares, and durations are hardcoded mock data.\n"
        "• Bookings stay in session memory only—no real IRCTC calls."
    )


# --- Header ---
st.markdown('<div class="hero-title">🚆 RailBook AI</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Natural-language train search (English & Hinglish) with time-of-day filtering and human-in-the-loop mock booking.</div>',
    unsafe_allow_html=True,
)

# --- Search Bar ---
c_input, c_btn, c_clr = st.columns([6, 1.3, 1])
with c_input:
    query = st.text_input(
        "Where do you want to go?",
        key="query_input",
        label_visibility="collapsed",
        placeholder="e.g. kal Lucknow se Delhi evening train, cheapest option",
    )
with c_btn:
    search_clicked = st.button("Search", type="primary", use_container_width=True)
with c_clr:
    if st.button("Clear", use_container_width=True):
        clear_all()
        st.rerun()

# --- Quick Example Chips ---
examples = [
    "Delhi to Jaipur this Friday, cheapest option",
    "morning train Roorkee to Delhi tomorrow",
    "3AC Mumbai to Delhi, 15 January evening",
    "I want to go to Jaipur",
]
chip_cols = st.columns(len(examples))
for col, ex in zip(chip_cols, examples):
    if col.button(ex, use_container_width=True):
        st.session_state.query_input = ex
        run_search(ex)
        st.rerun()

if search_clicked:
    run_search(query)

st.markdown("---")

# --- Main Workspace ---
left, right = st.columns([1.65, 1], gap="large")

parsed = st.session_state.parsed
problems = st.session_state.problems
is_stale = bool(st.session_state.last_query and query.strip() != st.session_state.last_query)

with left:
    st.markdown("#### Available Options")

    if is_stale:
        st.warning("Query changed — click **Search** to refresh results before booking.")

    if parsed is None:
        st.info("Enter a request above or click one of the example prompts to search.")
    elif isinstance(parsed, dict) and parsed.get("error"):
        st.error(f"Could not parse request: {parsed['error']}")
    elif problems:
        st.warning("Please fix or clarify before searching:\n" + "\n".join(f"- {p}" for p in problems))
    else:
        time_choices = ["all", "morning", "afternoon", "evening", "night"]
        selected_window = st.segmented_control(
            "Departure time window",
            options=time_choices,
            key="time_filter",
            format_func=lambda x: "Any time" if x == "all" else x.capitalize(),
        )

        active_req = dict(parsed)
        active_req["time_window"] = None if selected_window == "all" else selected_window
        options = search(active_req)

        if not options:
            st.info("No matching mock trains found for that class and time window. Try **Any time**.")
        else:
            safe_idx = min(st.session_state.selected_idx, len(options) - 1)
            labels = [
                f"{t['train']}  •  {t['departure']} ({t['period']})  •  {t['travel_class']}  •  Rs {t['fare_inr']}  •  {t['hours']} h"
                for t in options
            ]
            selected_label = st.radio(
                "Select a train",
                labels,
                index=safe_idx,
                label_visibility="collapsed",
            )
            st.session_state.selected_idx = labels.index(selected_label)

            for i, t in enumerate(options):
                cls_name = "train-card selected" if i == st.session_state.selected_idx else "train-card"
                st.markdown(
                    f"""
                    <div class="{cls_name}">
                        <div>
                            <div class="train-name">{t['train']}</div>
                            <div class="train-meta">
                                <span class="badge">{t['departure']} • {t['period'].capitalize()}</span>
                                <span class="badge">{t['travel_class']}</span>
                                <span class="badge">{t['hours']} h</span>
                                <span>{parsed.get('source')} → {parsed.get('destination')}</span>
                            </div>
                        </div>
                        <div class="train-price">Rs {t['fare_inr']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            chosen = options[st.session_state.selected_idx]

            if st.button(
                f"Confirm Mock Booking — {chosen['train']} at {chosen['departure']} (Rs {chosen['fare_inr']})",
                type="primary",
                disabled=is_stale,
                use_container_width=True,
            ):
                booking = {
                    "train": chosen["train"],
                    "travel_class": chosen["travel_class"],
                    "fare_inr": chosen["fare_inr"],
                    "hours": chosen["hours"],
                    "departure": chosen["departure"],
                    "period": chosen["period"],
                    "source": parsed["source"],
                    "destination": parsed["destination"],
                    "date": parsed["date"],
                    "time": datetime.now().strftime("%H:%M:%S"),
                }
                st.session_state.bookings.append(booking)
                st.markdown(
                    f"""
                    <div class="ticket-box">
                        <strong>Mock Booking Confirmed</strong><br/>
                        {booking['train']} ({booking['travel_class']}) • {booking['source']} → {booking['destination']}<br/>
                        Date: <b>{booking['date']}</b> • Departure: <b>{booking['departure']} ({booking['period'].capitalize()})</b> • Duration: <b>{booking['hours']} h</b><br/>
                        Fare: <b>Rs {booking['fare_inr']}</b>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

with right:
    st.markdown("#### Extracted Intent")
    if parsed and isinstance(parsed, dict) and not parsed.get("error"):
        c1, c2 = st.columns(2)
        c1.metric("From", parsed.get("source") or "—")
        c2.metric("To", parsed.get("destination") or "—")

        c3, c4 = st.columns(2)
        c3.metric("Date", parsed.get("date") or "—")
        c4.metric("Time", (parsed.get("time_window") or "Any").capitalize())

        c5, c6 = st.columns(2)
        c5.metric("Class", parsed.get("travel_class") or "Any")
        c6.metric("Preference", (parsed.get("preference") or "None").capitalize())

        with st.expander("View raw JSON output"):
            st.json(parsed)
    else:
        st.caption("Structured fields extracted by the LLM will appear here.")

        