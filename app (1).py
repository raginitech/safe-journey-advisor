"""Safe Journey Advisor: Streamlit user interface."""

import math
from datetime import time
from html import escape

import streamlit as st
from streamlit_geolocation import streamlit_geolocation

from risk_logic import (
    HELPLINES,
    MAX_SCORE,
    MODES,
    ROUTES,
    build_message,
    calculate_risk,
    format_duration,
    get_tips,
    is_valid_coordinates,
    maps_link,
    normalize_phone,
    score_breakdown,
    suggest_improvements,
    trip_minutes,
    whatsapp_url,
)

# Colours and type: ink navy (night), lamp amber (street light), cool paper background.
STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800&family=Figtree:wght@400;500;600;700&display=swap');
:root {
  --ink: #14193A; --ink-soft: #5A6082; --paper: #F4F5FA; --line: #DEE1EE;
  --lamp: #F4B63F; --indigo: #3D4DB7; --wa: #137A45;
  --display: 'Bricolage Grotesque', 'Segoe UI', sans-serif;
  --body: 'Figtree', 'Segoe UI', system-ui, sans-serif;
}
html, body, [data-testid="stApp"], [data-testid="stAppViewContainer"] {
  background: var(--paper); color: var(--ink); font-family: var(--body);
}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stToolbar"], [data-testid="stDecoration"], footer {display: none;}
[data-testid="stMainBlockContainer"] {max-width: 600px; padding: 1rem 1rem 3rem;}
p, li, label, input, textarea, select, button {font-family: var(--body);}

/* Hero */
.hero {background: var(--ink); color: #fff; border-radius: 24px; overflow: hidden;
       padding: 1.6rem 1.4rem 0; margin-bottom: .9rem;}
.hero h1 {font-family: var(--display); font-weight: 800; font-size: 2.1rem; line-height: 1.05;
          letter-spacing: -0.02em; margin: 0; padding: 0; color: #fff;}
.hero p {margin: .6rem 0 0; color: #C9CEEA; font-size: 1rem; line-height: 1.45; max-width: 30ch;}
.hero svg {display: block; width: 100%; height: auto; margin-top: .4rem;}

/* Helplines */
.sos {display: grid; grid-template-columns: 1.3fr 1fr 1fr; gap: .5rem; margin-bottom: 1.1rem;}
.sos a {text-align: center; padding: .55rem .4rem; border-radius: 16px; line-height: 1.2;
        font-weight: 700; font-size: 1.05rem; text-decoration: none; background: #fff;
        color: var(--ink) !important; border: 1.5px solid var(--line); min-height: 52px;
        display: flex; flex-direction: column; align-items: center; justify-content: center;}
.sos a.main {background: #C8352F; border-color: #C8352F; color: #fff !important;}
.sos a span {font-weight: 500; font-size: .76rem; opacity: .85;}

/* Section cards */
.st-key-trip, .st-key-where {background: #fff; border: 1px solid var(--line);
  border-radius: 20px; padding: 1.1rem 1.1rem .5rem; margin-bottom: 1rem;}
.sec h3 {font-family: var(--display); font-weight: 700; font-size: 1.25rem;
         letter-spacing: -0.01em; margin: 0; padding: 0; color: var(--ink);}
.sec p {margin: .2rem 0 .9rem; color: var(--ink-soft); font-size: .92rem;}

/* Form widgets */
[data-testid="stWidgetLabel"] p {font-weight: 600; font-size: .9rem; color: var(--ink);}
[data-baseweb="input"], [data-baseweb="select"] > div {
  border-radius: 12px !important; background: #fff; border: 1.5px solid var(--line) !important;
  min-height: 46px;}
[data-baseweb="base-input"] {background: transparent !important; border-radius: 12px !important;}
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within {
  border-color: var(--indigo) !important; box-shadow: 0 0 0 3px rgba(61,77,183,.18);}
[data-testid="stCaptionContainer"] {color: var(--ink-soft);}

/* Location status */
.pill {display: inline-flex; align-items: center; gap: .5rem; padding: .45rem .8rem;
       border-radius: 999px; font-size: .88rem; font-weight: 600; margin: .3rem 0 .8rem;}
.pill i {width: .6rem; height: .6rem; border-radius: 50%; display: inline-block;}
.pill.ok {background: #E3F5EC; color: #0F5C3A;} .pill.ok i {background: #1E9E6A;}
.pill.wait {background: #EEF0F8; color: var(--ink-soft);} .pill.wait i {background: #A3A9C8;}

/* Keep the two trip columns side by side, even on a phone */
.st-key-trip [data-testid="stHorizontalBlock"] {flex-wrap: nowrap; gap: .8rem;}
.st-key-trip [data-testid="stColumn"] {min-width: 0; flex: 1 1 0;}
iframe {border-radius: 12px;}

/* Buttons */
[data-testid="stElementContainer"]:has([data-testid="stButton"]),
[data-testid="stElementContainer"]:has([data-testid="stLinkButton"]),
[data-testid="stButton"], [data-testid="stLinkButton"] {width: 100% !important;}
[data-testid="stBaseButton-primary"] p {font-weight: 700; font-size: 1.05rem;}
[data-testid="stBaseButton-primary"] {
  width: 100%; min-height: 54px; border-radius: 14px; border: 0;
  background: var(--lamp); color: var(--ink); font-weight: 700; font-size: 1.05rem;}
[data-testid="stBaseButton-primary"]:hover {background: #FFC85A; color: var(--ink);}
[data-testid="stBaseButton-primary"]:focus-visible {outline: 3px solid var(--indigo); outline-offset: 2px;}
a[data-testid^="stBaseLinkButton"] {
  width: 100%; min-height: 54px; border-radius: 14px; border: 0; background: var(--wa);
  color: #fff !important; font-weight: 700; font-size: 1.05rem; justify-content: center;}
a[data-testid^="stBaseLinkButton"]:hover {background: #0F6638;}
a[data-testid^="stBaseLinkButton"] p {color: #fff !important; font-weight: 700;}

/* Result */
.result {border-radius: 22px; padding: 1.2rem; display: flex; gap: 1.1rem; align-items: center;
         margin: 1.2rem 0 .4rem; animation: pop .35s ease-out;}
.result.Low {background: #E3F5EC; color: #0F5C3A; border: 1px solid #BFE6D2;}
.result.Medium {background: #FFF3D1; color: #6B4700; border: 1px solid #F3DC9A;}
.result.High {background: #FDE6E4; color: #8A1F1A; border: 1px solid #F5C0BC;}
.result h2 {font-family: var(--display); font-weight: 800; font-size: 1.8rem; line-height: 1.05;
            letter-spacing: -0.02em; margin: 0; padding: 0; color: inherit;}
.result p {margin: .35rem 0 0; font-size: 1rem; line-height: 1.4;}
.gauge {width: 104px; height: 104px; flex: none;}
.g-num {font-family: var(--display); font-weight: 800; font-size: 34px; fill: currentColor;}
.g-of {font-size: 11px; font-weight: 600; fill: currentColor; opacity: .75;}
.trip-time {color: var(--ink-soft); font-size: .9rem; margin: 0 0 .6rem;}
.block h4 {font-family: var(--display); font-weight: 700; font-size: 1.05rem; margin: 1.2rem 0 .5rem;
           padding: 0; color: var(--ink);}
.chips {display: flex; flex-wrap: wrap; gap: .45rem;}
.chip {background: #fff; border: 1.5px solid var(--line); border-radius: 999px;
       padding: .35rem .75rem; font-size: .9rem; font-weight: 500;}
.chip b {font-weight: 700; color: #C8352F; margin-left: .3rem;}
.tips {list-style: none; margin: 0; padding: 0;}
.tips li {position: relative; padding: .55rem 0 .55rem 1.5rem; border-bottom: 1px solid var(--line);
          line-height: 1.45; font-size: .98rem;}
.tips li:last-child {border-bottom: 0;}
.tips li::before {content: ""; position: absolute; left: .15rem; top: 1rem; width: .6rem;
                  height: .6rem; border-radius: 50%; background: var(--lamp);
                  box-shadow: 0 0 0 4px rgba(244,182,63,.25);}
.swap {display: flex; justify-content: space-between; align-items: center; gap: .8rem;
       padding: .65rem 0; border-bottom: 1px solid var(--line); font-size: .98rem;}
.swap:last-child {border-bottom: 0;}
.lvl {padding: .2rem .65rem; border-radius: 999px; font-weight: 700; font-size: .85rem; white-space: nowrap;}
.lvl.Low {background: #E3F5EC; color: #0F5C3A;} .lvl.Medium {background: #FFF3D1; color: #6B4700;}
.lvl.High {background: #FDE6E4; color: #8A1F1A;}
.note {color: var(--ink-soft); font-size: .85rem; margin-top: 1.5rem; line-height: 1.5;}
[data-testid="stCode"] pre, [data-testid="stCode"] code {white-space: pre-wrap !important;
  overflow-wrap: anywhere; font-size: .88rem;}
[data-testid="stCode"] pre {border-radius: 14px;}
@keyframes pop {from {opacity: 0; transform: translateY(8px);} to {opacity: 1; transform: none;}}
@media (prefers-reduced-motion: reduce) {.result {animation: none;}}
@media (max-width: 420px) {.hero h1 {font-size: 1.8rem;} .gauge {width: 88px; height: 88px;}
  .result h2 {font-size: 1.5rem;}}
</style>
"""

HERO = (
    '<div class="hero"><h1>Walk home with a plan.</h1>'
    "<p>Check how risky tonight's route is, then tell someone you trust before you leave.</p>"
    '<svg viewBox="0 0 600 150" role="img" aria-label="A lit path from a hostel to a destination under the moon">'
    '<circle cx="60" cy="22" r="1.6" fill="#8A92C4"/><circle cx="170" cy="48" r="1.4" fill="#8A92C4"/>'
    '<circle cx="300" cy="18" r="1.8" fill="#8A92C4"/><circle cx="410" cy="40" r="1.4" fill="#8A92C4"/>'
    '<circle cx="540" cy="30" r="16" fill="#F6E6B4"/><circle cx="548" cy="26" r="14" fill="#14193A"/>'
    '<path d="M20 132 C 130 92, 210 150, 310 112 S 480 72, 580 106" fill="none" stroke="#F4B63F" '
    'stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>'
    '<line x1="150" y1="126" x2="150" y2="84" stroke="#8A92C4" stroke-width="2"/>'
    '<circle cx="150" cy="80" r="22" fill="#F4B63F" opacity=".18"/><circle cx="150" cy="80" r="5" fill="#F4B63F"/>'
    '<line x1="420" y1="98" x2="420" y2="58" stroke="#8A92C4" stroke-width="2"/>'
    '<circle cx="420" cy="54" r="22" fill="#F4B63F" opacity=".18"/><circle cx="420" cy="54" r="5" fill="#F4B63F"/>'
    '<circle cx="20" cy="132" r="6" fill="#fff"/><circle cx="580" cy="106" r="8" fill="none" '
    'stroke="#F4B63F" stroke-width="3"/><circle cx="580" cy="106" r="3" fill="#F4B63F"/></svg></div>'
)

LEVELS = {
    "Low": {"ring": "#1E9E6A", "advice": "Looks fine to go. Keep your phone charged."},
    "Medium": {"ring": "#D9A100", "advice": "Go carefully, and tell someone before you leave."},
    "High": {"ring": "#D6403A", "advice": "Avoid going alone if you can. Send the alert first."},
}


def section(title, subtitle):
    st.markdown(f'<div class="sec"><h3>{escape(title)}</h3><p>{escape(subtitle)}</p></div>',
                unsafe_allow_html=True)


def show_header():
    st.markdown(STYLE, unsafe_allow_html=True)
    st.markdown(HERO, unsafe_allow_html=True)
    links = []
    for index, (name, number) in enumerate(HELPLINES.items()):
        short = name.split(" (")[0]
        css = "main" if index == 0 else ""
        links.append(f'<a class="{css}" href="tel:{number}">{number}<span>{escape(short)}</span></a>')
    st.markdown(f'<div class="sos">{"".join(links)}</div>', unsafe_allow_html=True)


def read_journey_form():
    """Show the journey form and return what the user entered."""
    section("Your trip", "Tell us when, how and where you are going.")
    col_a, col_b = st.columns(2)
    with col_a:
        travel_time = st.time_input("Travel time", value=time(21, 0))
    with col_b:
        reach_by = st.time_input("Reach by", value=time(21, 30))
    col_c, col_d = st.columns(2)
    with col_c:
        mode = st.selectbox("How are you travelling?", MODES)
    with col_d:
        route = st.selectbox("Route type", ROUTES)
    alone = st.radio("Are you alone?", ["Alone", "With someone"], horizontal=True) == "Alone"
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
    section("Share your location", "Optional. Tap the target icon and choose Allow. It goes into your alert as a Google Maps link.")
    location = streamlit_geolocation() or {}
    lat, lon = location.get("latitude"), location.get("longitude")
    if is_valid_coordinates(lat, lon):
        st.markdown('<span class="pill ok"><i></i>Location ready and added to your alert</span>',
                    unsafe_allow_html=True)
        return lat, lon
    st.markdown('<span class="pill wait"><i></i>No location yet. Your alert will say it is not shared.</span>',
                unsafe_allow_html=True)
    return None


def gauge_svg(score, colour):
    circumference = 2 * math.pi * 44
    arc = ""
    if score > 0:
        dash = circumference * score / MAX_SCORE
        arc = (f'<circle cx="55" cy="55" r="44" fill="none" stroke="{colour}" stroke-width="10" '
               f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {circumference:.1f}" '
               'transform="rotate(-90 55 55)"/>')
    return (
        f'<svg class="gauge" viewBox="0 0 110 110" role="img" aria-label="Score {score} of {MAX_SCORE}">'
        '<circle cx="55" cy="55" r="44" fill="none" stroke="currentColor" stroke-opacity=".15" stroke-width="10"/>'
        f'{arc}<text x="55" y="59" text-anchor="middle" class="g-num">{score}</text>'
        f'<text x="55" y="77" text-anchor="middle" class="g-of">of {MAX_SCORE}</text></svg>'
    )


def show_risk_level(result):
    info = LEVELS[result["level"]]
    st.markdown(
        f'<div class="result {result["level"]}">{gauge_svg(result["score"], info["ring"])}'
        f'<div><h2>{result["level"]} risk</h2><p>{escape(info["advice"])}</p></div></div>',
        unsafe_allow_html=True,
    )


def show_breakdown_and_tips(journey, hour):
    args = (hour, journey["alone"], journey["poor_light"], journey["route"], journey["mode"])

    breakdown = score_breakdown(*args)
    if breakdown:
        chips = "".join(f'<span class="chip">{escape(reason)}<b>+{points}</b></span>'
                        for reason, points in breakdown)
        body = f'<div class="chips">{chips}</div>'
    else:
        body = '<div class="chips"><span class="chip">Nothing adds risk right now</span></div>'
    st.markdown(f'<div class="block"><h4>Why this score</h4>{body}</div>', unsafe_allow_html=True)

    tips = "".join(f"<li>{escape(tip)}</li>" for tip in get_tips(*args))
    st.markdown(f'<div class="block"><h4>What to do</h4><ul class="tips">{tips}</ul></div>',
                unsafe_allow_html=True)

    suggestions = suggest_improvements(*args)
    if suggestions:
        rows = "".join(
            f'<div class="swap"><span>{escape(item["action"])}</span>'
            f'<span class="lvl {item["level"]}">Becomes {item["level"]}</span></div>'
            for item in suggestions
        )
        st.markdown(f'<div class="block"><h4>Ways to lower your risk</h4>{rows}</div>',
                    unsafe_allow_html=True)


def show_results(journey, coordinates):
    """Calculate the risk and show the level, tips and the WhatsApp alert."""
    hour = journey["travel_time"].hour
    try:
        phone = normalize_phone(journey["phone"])
        minutes = trip_minutes(journey["travel_time"], journey["reach_by"])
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
    st.markdown(f'<p class="trip-time">Expected trip time: {format_duration(minutes)}</p>',
                unsafe_allow_html=True)
    show_breakdown_and_tips(journey, hour)

    st.markdown('<div class="block"><h4>Your alert</h4></div>', unsafe_allow_html=True)
    st.code(message, language=None)
    st.link_button("Send alert on WhatsApp", whatsapp_url(message, phone), type="primary")


def show_footer():
    st.markdown(
        '<p class="note">This app is a planning aid. It does not send alerts by itself '
        "and cannot replace emergency services. In danger, call 112.</p>",
        unsafe_allow_html=True,
    )


def main():
    st.set_page_config(page_title="Safe Journey Advisor", page_icon="🛡️", layout="centered")
    show_header()
    with st.container(key="trip"):
        journey = read_journey_form()
    with st.container(key="where"):
        coordinates = read_location()
    # Remember the click, so results stay visible when the location button reruns the page.
    if st.button("Check my journey", type="primary"):
        st.session_state["checked"] = True
    if st.session_state.get("checked"):
        show_results(journey, coordinates)
    show_footer()


main()
