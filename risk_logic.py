"""Rule-based logic for the Safe Journey Advisor.

Pure Python with no Streamlit code, so every function here can be tested alone.
"""

import re
from urllib.parse import quote

MODES = ["Walking", "Cab or auto", "Public transport", "Own vehicle"]
ROUTES = ["Busy road", "Quiet lane", "Isolated area"]
HELPLINES = {
    "Emergency (police, fire, ambulance)": "112",
    "Women helpline": "1091",
    "Women in distress": "181",
}

MAX_SCORE = 9
LOW_MAX = 2
MEDIUM_MAX = 5

TIME_POINTS = {"day": 0, "evening": 1, "night": 2}
ROUTE_POINTS = {"Busy road": 0, "Quiet lane": 1, "Isolated area": 2}
ALONE_POINTS = 2
POOR_LIGHT_POINTS = 2
WALKING_POINTS = 1


def time_band(hour):
    """Return 'day', 'evening' or 'night' for an hour between 0 and 23."""
    if isinstance(hour, bool) or not isinstance(hour, int) or not 0 <= hour <= 23:
        raise ValueError("Hour must be a whole number between 0 and 23.")
    if 6 <= hour < 17:
        return "day"
    if 17 <= hour < 20:
        return "evening"
    return "night"


def calculate_risk(hour, alone, poor_lighting, route, mode):
    """Add up risk points and return {'score', 'level', 'band'}."""
    if route not in ROUTE_POINTS:
        raise ValueError("Unknown route type.")
    if mode not in MODES:
        raise ValueError("Unknown travel mode.")

    band = time_band(hour)
    score = TIME_POINTS[band] + ROUTE_POINTS[route]
    score += ALONE_POINTS if alone else 0
    score += POOR_LIGHT_POINTS if poor_lighting else 0
    score += WALKING_POINTS if mode == "Walking" else 0

    if score <= LOW_MAX:
        level = "Low"
    elif score <= MEDIUM_MAX:
        level = "Medium"
    else:
        level = "High"
    return {"score": score, "level": level, "band": band}


def score_breakdown(hour, alone, poor_lighting, route, mode):
    """Return a list of (reason, points) for every factor that added risk."""
    band = time_band(hour)
    if route not in ROUTE_POINTS:
        raise ValueError("Unknown route type.")
    if mode not in MODES:
        raise ValueError("Unknown travel mode.")
    items = []
    if TIME_POINTS[band]:
        items.append((f"{band.capitalize()} travel", TIME_POINTS[band]))
    if alone:
        items.append(("Travelling alone", ALONE_POINTS))
    if poor_lighting:
        items.append(("Poor lighting", POOR_LIGHT_POINTS))
    if ROUTE_POINTS[route]:
        items.append((route, ROUTE_POINTS[route]))
    if mode == "Walking":
        items.append(("Walking", WALKING_POINTS))
    return items


def suggest_improvements(hour, alone, poor_lighting, route, mode):
    """Return changes the user could make that would lower the score.

    Each item is {'action', 'score', 'level'} describing the new result.
    """
    base = calculate_risk(hour, alone, poor_lighting, route, mode)["score"]
    options = []
    if alone:
        options.append(("Travel with a friend or hostel mate", {"alone": False}))
    if route != "Busy road":
        options.append(("Take a busier road", {"route": "Busy road"}))
    if mode == "Walking":
        options.append(("Take a cab or auto instead of walking", {"mode": "Cab or auto"}))

    suggestions = []
    for action, change in options:
        params = {"hour": hour, "alone": alone, "poor_lighting": poor_lighting,
                  "route": route, "mode": mode}
        params.update(change)
        new = calculate_risk(**params)
        if new["score"] < base:
            suggestions.append({"action": action, "score": new["score"], "level": new["level"]})
    return suggestions


def trip_minutes(start, reach_by):
    """Minutes from start to reach_by (time objects). Past midnight is allowed.

    Raises ValueError if both times are the same.
    """
    minutes = (reach_by.hour * 60 + reach_by.minute) - (start.hour * 60 + start.minute)
    minutes %= 24 * 60
    if minutes == 0:
        raise ValueError("Reach-by time must be different from your travel time.")
    return minutes


def format_duration(minutes):
    """Return text like '45 min' or '1 h 15 min'."""
    hours, mins = divmod(minutes, 60)
    if hours and mins:
        return f"{hours} h {mins} min"
    return f"{hours} h" if hours else f"{mins} min"


def get_tips(hour, alone, poor_lighting, route, mode):
    """Return a list of safety tips that match the journey."""
    band = time_band(hour)
    tips = []
    if band == "night":
        tips.append("Night travel: use a booked cab or travel with a friend if you can.")
    elif band == "evening":
        tips.append("Evening: try to finish your trip before it gets fully dark.")
    if alone:
        tips.append("Share your live location and stay reachable on your phone.")
    if poor_lighting:
        tips.append("Poor lighting: stay on the better lit side of the road.")
    if route == "Isolated area":
        tips.append("Isolated route: pick a busier road, even if it is longer.")
    elif route == "Quiet lane":
        tips.append("Quiet lane: stay on a call with someone while you walk.")
    if mode == "Walking" and band != "day":
        tips.append("Walking after dark: keep your phone charged and your hands free.")
    if mode == "Cab or auto":
        tips.append("Cab or auto: share the vehicle number and trip details with your contact.")
    if not tips:
        tips.append("Looks fine. Still, keep your phone charged and tell someone your plan.")
    return tips


def is_valid_coordinates(lat, lon):
    """True only for real numbers inside the valid latitude and longitude range."""
    for value in (lat, lon):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
    return -90 <= lat <= 90 and -180 <= lon <= 180


def maps_link(lat, lon):
    """Build a Google Maps link for the given coordinates."""
    if not is_valid_coordinates(lat, lon):
        raise ValueError("Invalid coordinates.")
    return f"https://www.google.com/maps?q={lat:.6f},{lon:.6f}"


def clean_text(value, max_len=60):
    """Remove control characters, squeeze spaces and cut to max_len."""
    text = re.sub(r"[\x00-\x1f\x7f]", " ", str(value or ""))
    return " ".join(text.split())[:max_len]


def normalize_phone(raw):
    """Return digits with country code, '' if empty. Raise ValueError if invalid.

    A 10-digit number is assumed to be Indian and gets 91 added in front.
    """
    digits = re.sub(r"[\s\-+()]", "", str(raw or ""))
    if digits == "":
        return ""
    if not digits.isdigit():
        raise ValueError("Phone number should contain digits only.")
    if len(digits) == 10:
        digits = "91" + digits
    if not 11 <= len(digits) <= 15:
        raise ValueError("Enter a valid number with country code, like 919876543210.")
    return digits


def build_message(destination, mode, start_time, reach_by, level, maps_url=None):
    """Create the alert text that will be sent on WhatsApp."""
    place = clean_text(destination)
    if not place:
        raise ValueError("Enter where you are going.")
    location_line = f"My location: {maps_url}" if maps_url else "My location: not shared."
    return (
        f"Hi, I am travelling to {place} by {mode.lower()}, starting at {start_time}. "
        f"I will reach by {reach_by}.\n"
        f"Journey risk: {level}.\n"
        f"{location_line}\n"
        f'If I do not message "safe" by {reach_by}, please call me.'
    )


def whatsapp_url(message, phone=""):
    """Return a wa.me link with the message filled in. Empty phone lets the user pick a chat."""
    base = f"https://wa.me/{phone}" if phone else "https://wa.me/"
    return f"{base}?text={quote(message)}"
