import json, os
from datetime import date
from groq import Groq

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
CITIES = ["Delhi", "Jaipur", "Mumbai", "Roorkee", "Lucknow"]
CLASSES = ["SL", "3A", "2A", "CC"]
TIME_WINDOWS = ["morning", "afternoon", "evening", "night"]

PROMPT = """Extract a train booking request as JSON with keys:
source, destination, date (YYYY-MM-DD), time_window, travel_class, preference.
Today is {today} ({day}). Cities: {cities}. Classes: {classes}.
time_window is one of {time_windows} (morning: 05:00-11:59, afternoon: 12:00-16:59, evening: 17:00-20:59, night: 21:00-04:59), else null.
preference is "cheapest" or "fastest", else null.
Use null for anything the user did not say. Never guess."""


def _period_for_hour(hhmm: str) -> str:
    hour = int(hhmm.split(":")[0])
    if 5 <= hour < 12:
        return "morning"
    if 12 <= hour < 17:
        return "afternoon"
    if 17 <= hour < 21:
        return "evening"
    return "night"


def parse(text, today=None):
    today = today or date.today()
    system = PROMPT.format(
        today=today,
        day=today.strftime("%A"),
        cities=CITIES,
        classes=CLASSES,
        time_windows=TIME_WINDOWS,
    )
    reply = Groq().chat.completions.create(
        model=MODEL,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": text},
        ],
    )
    data = json.loads(reply.choices[0].message.content)
    if data.get("time_window") not in TIME_WINDOWS:
        data["time_window"] = None
    return data


def validate(req, today=None):
    """Return a list of problems. An empty list means we can search."""
    today = today or date.today()
    problems = []
    for key in ("source", "destination"):
        if req.get(key) not in CITIES:
            problems.append(f"Tell me a valid {key}: {', '.join(CITIES)}")
    if req.get("source") and req.get("source") == req.get("destination"):
        problems.append("Source and destination are the same")
    try:
        if date.fromisoformat(req.get("date")) < today:
            problems.append("That date is in the past")
    except (TypeError, ValueError):
        problems.append("Which date?")
    if req.get("travel_class") not in CLASSES + [None]:
        problems.append(f"Class must be one of {', '.join(CLASSES)}")
    if req.get("time_window") not in TIME_WINDOWS + [None]:
        problems.append(f"Time window must be one of {', '.join(TIME_WINDOWS)}")
    return problems


# Dummy data: (name, class, fare_inr, hours, departure_hhmm)
TRAINS = [
    ("Shatabdi (mock)", "CC", 850, 4.5, "06:30"),
    ("Express (mock)", "SL", 320, 7.0, "14:15"),
    ("Express (mock)", "3A", 780, 7.0, "18:45"),
    ("Superfast (mock)", "2A", 1250, 5.0, "22:10"),
]


def search(req):
    time_filter = req.get("time_window")
    rows = []
    for name, travel_class, fare_inr, hours, departure in TRAINS:
        period = _period_for_hour(departure)
        if req.get("travel_class") not in (None, travel_class):
            continue
        if time_filter not in (None, "all", period):
            continue
        rows.append({
            "train": name,
            "travel_class": travel_class,
            "fare_inr": fare_inr,
            "hours": hours,
            "departure": departure,
            "period": period,
        })
    key = "hours" if req.get("preference") == "fastest" else "fare_inr"
    return sorted(rows, key=lambda r: r[key])

