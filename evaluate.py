from datetime import date
from agent import parse

TODAY = date(2027, 1, 4)  # a Monday, fixed so results are repeatable
CASES = [  # (query, expected fields). Add 20+ of your own, including Hinglish.
    ("Delhi to Jaipur tomorrow", {"source": "Delhi", "destination": "Jaipur", "date": "2027-01-05"}),
    ("cheapest train from Roorkee to Delhi on 10 Jan", {"source": "Roorkee", "date": "2027-01-10", "preference": "cheapest"}),
    ("3AC Mumbai to Delhi, 15 January", {"travel_class": "3A", "date": "2027-01-15"}),
    ("kal Lucknow se Delhi jana hai", {"source": "Lucknow", "destination": "Delhi", "date": "2027-01-05"}),
    ("I want to go to Jaipur", {"source": None, "destination": "Jaipur", "date": None}),
]

passed = 0
for query, expected in CASES:
    try:
        got = parse(query, TODAY)
    except Exception as e:
        got = {"error": str(e)}
    ok = "error" not in got and all(got.get(k) == v for k, v in expected.items())
    passed += ok
    print("PASS" if ok else "FAIL", query, "" if ok else got)
print(f"{passed}/{len(CASES)} passed")
