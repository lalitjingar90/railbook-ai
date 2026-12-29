# Booking Agent (demo)
Turns a plain-language request into a train search, then books (mock) only after you confirm.

## Run
1. `pip install -r requirements.txt`
2. Get a free API key from console.groq.com and set it: `export GROQ_API_KEY=...`
   (Windows PowerShell: `$env:GROQ_API_KEY="..."`)
3. `streamlit run app.py`
4. `python evaluate.py`

## Limits
Trains and fares are dummy data (same list for every route). No real bookings.
