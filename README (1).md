# Safe Journey Advisor

**Chosen vertical:** Campus

**Live application:** ADD-YOUR-STREAMLIT-LINK-HERE

## Problem identified
Students, especially women, often travel alone between campus, hostels, libraries and home in the evening or at night. They rarely have a quick way to judge how risky a trip is, and informing someone they trust takes several manual steps.

## Target audience
College and university students (persona: a first-year student returning to her hostel after a late library session).

## Proposed solution
A simple web app that scores the risk of a planned journey, explains why the score is what it is, suggests ways to lower it, gives matching safety tips, and creates a ready-to-send WhatsApp alert that includes a Google Maps link to the student's current location.

## Approach and logic
Rule-based scoring (0 to 9 points), no AI API and no stored data:

| Factor | Points |
| --- | --- |
| Time: day / evening / night | 0 / 1 / 2 |
| Travelling alone | 2 |
| Poor lighting | 2 |
| Route: busy road / quiet lane / isolated area | 0 / 1 / 2 |
| Walking | 1 |

Score 0-2 is Low, 3-5 is Medium, 6-9 is High. The app shows a points breakdown ("Why this score"), tips for each factor, and "Ways to lower your risk", which re-scores the trip with one change at a time (travel with someone, busier road, cab instead of walking). The alert message is built from the journey details and, if the user allows it, the browser location.

## Technology stack
Python, Streamlit, streamlit-geolocation, plain Python rules, pytest for tests. The logic (`risk_logic.py`) is kept separate from the interface (`app.py`).

## How it works
1. Enter travel time, mode, route, lighting, whether you are alone, destination and reach-by time.
2. Optionally tap the location button and allow location access.
3. Press "Check my journey" to see the risk level, score breakdown, tips and the alert message. Results stay on screen when you tap the location button afterwards.
4. Press "Send alert on WhatsApp" to open WhatsApp with the message prefilled.

## Running locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Testing
```
pip install pytest
pytest
```
The 21 tests cover time bands, risk levels, score breakdown, improvement suggestions, reach-by validation, invalid inputs, coordinates, phone numbers, message building and WhatsApp links.

## Assumptions and limitations
- This is a planning aid. It does not send alerts automatically, because a Streamlit app only runs while the page is open.
- Location needs browser permission and an HTTPS page. If it is not shared, the message says so.
- Risk scores come from simple rules, not real crime data.
- 10-digit phone numbers are assumed to be Indian and get +91 added.
- No data is stored or sent to any server; the WhatsApp link opens on the user's own device.
- Emergency numbers shown as tap-to-call buttons: 112 (emergency), 1091 (women helpline) and 181 (women in distress), India.
