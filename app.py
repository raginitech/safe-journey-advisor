"""Safe Journey Advisor: Streamlit user interface."""

from datetime import time

import streamlit as st
from streamlit_geolocation import streamlit_geolocation

from risk_logic import (
    HELPLINES,
    MAX_SCORE,
    MODES,
    ROUTES,
    build_message,
    calculate_risk,
    get_tips,
    is_valid_coordinates,
    maps_link,
    normalize_phone,
    whatsapp_url,
)


def show_header():
    st.title("Safe Journey Advisor")
    st.caption("Check your journey risk, get safety tips, and alert someone you trust in one tap.")


def read_journey_form():
    """Show the journey form and return what the user entered."""
    st.subheader("1. Your journey")
    left, right = st.columns(2)
    with left:
        travel_time = st.time_input("Travel time", value=time(21, 0))
        mode = st.selectbox("How are you travelling?", MODES)
        alone = st.radio("Are you alone?", ["Alone", "With someone"], horizontal=True) == "Alone"
    with right:
        reach_by = st.time_input("Reach by", value=time(21, 30))
        route = st.selectbox("Route type", ROUTES)
        poor_light = st.radio("Lighting on the route", ["Good", "Poor"], horizontal=True) == "Poor"

    destination = st.text_input("Going to", placeholder="Hostel gate", max_chars=60)
    phone = st.text_input(
        "Trusted contact's WhatsApp number (optional)",
        placeholder="9876543210",
        max_chars=16,
        help="10-digit Indian numbers get +91 added. Leave empty to pick a contact in WhatsApp.",
    )
    return {
        "travel_time": travel_time,
        "reach_by": reach_by,
        "mode": mode,
        "route": route,
        "alone": alone,
        "poor_light": poor_light,
        "destination": destination,
        "phone": phone,
    }


def read_location():
    """Ask the browser for the location. Return (lat, lon) or None."""
    st.subheader("2. Share your location (optional)")
    st.caption("Tap the button and allow location access in your browser.")
    location = streamlit_geolocation() or {}
    lat, lon = location.get("latitude"), location.get("longitude")
    if is_valid_coordinates(lat, lon):
        st.success("Location captured.")
        return lat, lon
    st.info("No location yet. The alert will say that location is not shared.")
    return None


def show_risk_level(result):
    summary = f"Risk level: {result['level']} ({result['score']} of {MAX_SCORE})"
    if result["level"] == "Low":
        st.success(summary)
    elif result["level"] == "Medium":
        st.warning(summary)
    else:
        st.error(summary)
    st.progress(result["score"] / MAX_SCORE)


def show_results(journey, coordinates):
    """Calculate the risk and show the level, tips and the WhatsApp alert."""
    hour = journey["travel_time"].hour
    try:
        phone = normalize_phone(journey["phone"])
        result = calculate_risk(
            hour, journey["alone"], journey["poor_light"], journey["route"], journey["mode"]
        )
        maps_url = maps_link(*coordinates) if coordinates else None
        message = build_message(
            journey["destination"],
            journey["mode"],
            journey["travel_time"].strftime("%H:%M"),
            journey["reach_by"].strftime("%H:%M"),
            result["level"],
            maps_url,
        )
    except ValueError as error:
        st.error(str(error))
        return

    show_risk_level(result)
    st.markdown("**Safety tips**")
    for tip in get_tips(
        hour, journey["alone"], journey["poor_light"], journey["route"], journey["mode"]
    ):
        st.markdown(f"- {tip}")

    st.markdown("**Your alert message**")
    st.code(message, language=None)
    st.link_button("Send alert on WhatsApp", whatsapp_url(message, phone))


def show_footer():
    st.divider()
    numbers = " | ".join(f"{name}: {number}" for name, number in HELPLINES.items())
    st.markdown(f"**In an emergency:** {numbers}")
    st.caption(
        "This app is a planning aid. It does not send alerts by itself "
        "and cannot replace emergency services."
    )


def main():
    st.set_page_config(page_title="Safe Journey Advisor", page_icon="🛡️", layout="centered")
    show_header()
    journey = read_journey_form()
    coordinates = read_location()
    st.subheader("3. Check and alert")
    if st.button("Check my journey", type="primary"):
        show_results(journey, coordinates)
    show_footer()


main()
