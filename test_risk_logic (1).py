import pytest

from risk_logic import (
    build_message,
    calculate_risk,
    clean_text,
    is_valid_coordinates,
    maps_link,
    normalize_phone,
    time_band,
    whatsapp_url,
)


def test_time_bands():
    assert time_band(10) == "day"
    assert time_band(18) == "evening"
    assert time_band(23) == "night"
    assert time_band(2) == "night"


def test_time_band_rejects_bad_hour():
    with pytest.raises(ValueError):
        time_band(24)


def test_low_risk():
    r = calculate_risk(10, False, False, "Busy road", "Cab or auto")
    assert r["level"] == "Low" and r["score"] == 0


def test_high_risk():
    r = calculate_risk(23, True, True, "Isolated area", "Walking")
    assert r["level"] == "High" and r["score"] == 9


def test_medium_risk():
    r = calculate_risk(18, True, False, "Quiet lane", "Cab or auto")
    assert r["level"] == "Medium"


def test_unknown_route_or_mode():
    with pytest.raises(ValueError):
        calculate_risk(10, False, False, "Moon", "Walking")
    with pytest.raises(ValueError):
        calculate_risk(10, False, False, "Busy road", "Rocket")


def test_coordinates():
    assert is_valid_coordinates(18.5, 73.8)
    assert not is_valid_coordinates(None, None)
    assert not is_valid_coordinates(91, 0)
    assert not is_valid_coordinates("18", "73")
    assert not is_valid_coordinates(True, False)


def test_maps_link():
    assert maps_link(18.5, 73.8) == "https://www.google.com/maps?q=18.500000,73.800000"
    with pytest.raises(ValueError):
        maps_link(200, 0)


def test_phone():
    assert normalize_phone("") == ""
    assert normalize_phone("98765 43210") == "919876543210"
    assert normalize_phone("+91-9876543210") == "919876543210"
    with pytest.raises(ValueError):
        normalize_phone("abc")
    with pytest.raises(ValueError):
        normalize_phone("12345")


def test_clean_text():
    assert clean_text("  hi\n\tthere  ") == "hi there"
    assert len(clean_text("x" * 500)) == 60


def test_message_needs_destination():
    with pytest.raises(ValueError):
        build_message("   ", "Walking", "21:00", "21:30", "High")


def test_message_contents():
    m = build_message("Hostel", "Walking", "21:00", "21:30", "High", "https://www.google.com/maps?q=1,2")
    assert "Hostel" in m and "High" in m and "google.com/maps" in m


def test_whatsapp_url_encodes():
    url = whatsapp_url("hi there\nsafe?", "919876543210")
    assert url.startswith("https://wa.me/919876543210?text=")
    assert " " not in url and "\n" not in url


# ---- New features ----
from datetime import time

from risk_logic import (
    HELPLINES,
    format_duration,
    score_breakdown,
    suggest_improvements,
    trip_minutes,
)


def test_breakdown_matches_score():
    args = (23, True, True, "Isolated area", "Walking")
    total = sum(points for _, points in score_breakdown(*args))
    assert total == calculate_risk(*args)["score"] == 9


def test_breakdown_empty_for_safe_trip():
    assert score_breakdown(10, False, False, "Busy road", "Cab or auto") == []


def test_breakdown_rejects_unknown_route():
    with pytest.raises(ValueError):
        score_breakdown(10, False, False, "Moon", "Walking")


def test_suggestions_lower_the_score():
    base = calculate_risk(23, True, True, "Isolated area", "Walking")["score"]
    suggestions = suggest_improvements(23, True, True, "Isolated area", "Walking")
    assert len(suggestions) == 3
    assert all(s["score"] < base for s in suggestions)


def test_no_suggestions_when_already_safe():
    assert suggest_improvements(10, False, False, "Busy road", "Cab or auto") == []


def test_trip_minutes():
    assert trip_minutes(time(21, 0), time(21, 30)) == 30
    assert trip_minutes(time(23, 45), time(0, 15)) == 30  # crosses midnight
    with pytest.raises(ValueError):
        trip_minutes(time(21, 0), time(21, 0))


def test_format_duration():
    assert format_duration(30) == "30 min"
    assert format_duration(60) == "1 h"
    assert format_duration(75) == "1 h 15 min"


def test_helplines_include_112_and_1091():
    assert "112" in HELPLINES.values() and "1091" in HELPLINES.values()
