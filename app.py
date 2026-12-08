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
    clean_text,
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

# Night-campus look: midnight page, glass cards, street-lamp amber accents.
STYLE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
:root {
  --night: #0A0E24; --text: #EEF0FA; --muted: #A9AFD3; --lamp: #FFB547; --moon: #F3E9D2;
  --glass: rgba(255,255,255,.06); --glass-line: rgba(255,255,255,.13);
  --display: 'Fraunces', Georgia, serif; --body: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif;
}
html, body, [data-testid="stApp"], [data-testid="stAppViewContainer"] {
  background: radial-gradient(1200px 600px at 50% -10%, #232A66 0%, rgba(35,42,102,0) 60%),
              linear-gradient(180deg, #0A0E24 0%, #0F1538 55%, #0A0E24 100%) fixed;
  color: var(--text); font-family: var(--body);}
[data-testid="stHeader"] {background: transparent;}
[data-testid="stToolbar"], [data-testid="stDecoration"], footer {display: none;}
[data-testid="stMainBlockContainer"] {max-width: 580px; padding: 1rem 1rem 3rem;}
p, li, label, input, textarea, select, button {font-family: var(--body);}
h1, h2, h3, h4 {color: var(--text);}

/* Hero */
.hero {border-radius: 28px; overflow: hidden; padding: 1.8rem 1.5rem 0; margin-bottom: .9rem;
  border: 1px solid var(--glass-line);
  background:
   radial-gradient(1.5px 1.5px at 8% 6%, #fff 60%, transparent), radial-gradient(1px 1px at 30% 5%, #fff 60%, transparent),
   radial-gradient(1.5px 1.5px at 52% 7%, #fff 60%, transparent), radial-gradient(1px 1px at 70% 14%, #fff 60%, transparent),
   radial-gradient(1.5px 1.5px at 88% 9%, #fff 60%, transparent), radial-gradient(1px 1px at 94% 30%, #fff 60%, transparent),
   radial-gradient(1px 1px at 78% 36%, #fff 60%, transparent), radial-gradient(1px 1px at 5% 52%, #fff 60%, transparent),
   linear-gradient(180deg, #0B1030 0%, #1F2563 48%, #5B3B84 75%, #E27A5C 100%);}
.hero h1 {font-family: var(--display); font-weight: 600; font-size: 2.5rem; line-height: 1.02;
  letter-spacing: -0.02em; margin: 0; padding: 0; color: #fff; max-width: 9em;}
.hero p {margin: .7rem 0 0; color: #D6D9F2; font-size: 1rem; line-height: 1.5; max-width: 32ch;}
.hero svg {display: block; width: calc(100% + 3rem); margin: .6rem -1.5rem 0; height: auto;}
.glow {animation: pulse 4.5s ease-in-out infinite; transform-box: fill-box; transform-origin: center;}
@keyframes pulse {0%,100% {opacity: .25; transform: scale(1);} 50% {opacity: .5; transform: scale(1.25);}}

/* Helplines */
.sos {display: grid; grid-template-columns: 1.25fr 1fr 1fr; gap: .55rem; margin-bottom: 1.1rem;}
.sos a {text-align: center; padding: .6rem .4rem; border-radius: 18px; line-height: 1.2;
  font-weight: 700; font-size: 1.1rem; text-decoration: none; color: var(--text) !important;
  background: var(--glass); border: 1px solid var(--glass-line); min-height: 56px;
  display: flex; flex-direction: column; align-items: center; justify-content: center;}
.sos a.main {background: linear-gradient(135deg, #FF6B5E, #D6372F); border-color: #FF8A80; color: #fff !important;
  box-shadow: 0 8px 24px rgba(255,107,94,.28);}
.sos a span {font-weight: 500; font-size: .74rem; opacity: .85;}

/* Cards */
.st-key-trip, .st-key-where {background: var(--glass); border: 1px solid var(--glass-line);
  border-radius: 24px; padding: 1.2rem 1.2rem .6rem; margin-bottom: 1rem;
  backdrop-filter: blur(10px); -webkit-backdrop-filter: blur(10px);}
.sec h3 {font-family: var(--display); font-weight: 600; font-size: 1.45rem; letter-spacing: -0.01em;
  margin: 0; padding: 0; color: var(--text);}
.sec p {margin: .25rem 0 1rem; color: var(--muted); font-size: .92rem; line-height: 1.45;}

/* Form widgets */
[data-testid="stWidgetLabel"] p {font-weight: 600; font-size: .9rem; color: var(--text);}
[data-baseweb="input"], [data-baseweb="select"] > div {
  border-radius: 14px !important; background: rgba(255,255,255,.07) !important;
  border: 1.5px solid var(--glass-line) !important; min-height: 48px;}
[data-baseweb="base-input"] {background: transparent !important; border-radius: 14px !important;}
input, [data-baseweb="select"] div {color: var(--text) !important;}
input::placeholder {color: #8087B3 !important;}
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within {
  border-color: var(--lamp) !important; box-shadow: 0 0 0 3px rgba(255,181,71,.22);}
[data-testid="stCaptionContainer"], [data-testid="stTooltipIcon"] {color: var(--muted);}
/* Radio options become pills */
[data-testid="stRadio"] [role="radiogroup"] {gap: .5rem;}
label[data-testid="stRadioOption"] {background: rgba(255,255,255,.06); border: 1.5px solid var(--glass-line);
  border-radius: 999px; padding: .45rem 1.05rem; margin: 0; cursor: pointer;}
label[data-testid="stRadioOption"] > div > div:first-child {display: none;}
label[data-testid="stRadioOption"][data-selected="true"], label[data-testid="stRadioOption"]:has(input:checked) {
  background: var(--lamp); border-color: var(--lamp);}
label[data-testid="stRadioOption"][data-selected="true"] p, label[data-testid="stRadioOption"]:has(input:checked) p {
  color: #1A1530 !important; font-weight: 700;}
label[data-testid="stRadioOption"]:has(input:focus-visible) {outline: 3px solid #fff; outline-offset: 2px;}
.st-key-trip [data-testid="stHorizontalBlock"] {flex-wrap: nowrap; gap: .8rem;}
.st-key-trip [data-testid="stColumn"] {min-width: 0; flex: 1 1 0;}
iframe {border-radius: 14px;}

/* Location status */
.pill {display: inline-flex; align-items: center; gap: .55rem; padding: .5rem .9rem;
  border-radius: 999px; font-size: .88rem; font-weight: 600; margin: .4rem 0 .9rem;}
.pill i {width: .6rem; height: .6rem; border-radius: 50%; display: inline-block;}
.pill.ok {background: rgba(74,222,154,.14); color: #7CF0B8; border: 1px solid rgba(74,222,154,.35);}
.pill.ok i {background: #4ADE9A; box-shadow: 0 0 8px #4ADE9A;}
.pill.wait {background: var(--glass); color: var(--muted); border: 1px solid var(--glass-line);}
.pill.wait i {background: #7B82AE;}

/* Buttons */
[data-testid="stElementContainer"]:has([data-testid="stButton"]),
[data-testid="stElementContainer"]:has([data-testid="stLinkButton"]),
[data-testid="stButton"], [data-testid="stLinkButton"] {width: 100% !important;}
[data-testid="stBaseButton-primary"] {width: 100%; min-height: 58px; border-radius: 18px; border: 0;
  background: linear-gradient(135deg, #FFC766, #FFA52E); color: #1A1530;
  box-shadow: 0 10px 28px rgba(255,165,46,.32);}
[data-testid="stBaseButton-primary"] p {font-weight: 700; font-size: 1.08rem; color: #1A1530 !important;}
[data-testid="stBaseButton-primary"]:hover {filter: brightness(1.06); color: #1A1530;}
[data-testid="stBaseButton-primary"]:focus-visible {outline: 3px solid #fff; outline-offset: 3px;}
a[data-testid^="stBaseLinkButton"] {width: 100%; min-height: 58px; border-radius: 18px; border: 0;
  background: linear-gradient(135deg, #2BC36E, #129654); justify-content: center;
  box-shadow: 0 10px 28px rgba(43,195,110,.3);}
a[data-testid^="stBaseLinkButton"] p {color: #fff !important; font-weight: 700; font-size: 1.08rem;}
a[data-testid^="stBaseLinkButton"]:hover {filter: brightness(1.07);}

/* Result */
.trip-line {color: var(--muted); font-size: .92rem; margin: 1.4rem 0 .5rem;}
.trip-line b {color: var(--text); font-weight: 600;}
.result {border-radius: 26px; padding: 1.3rem; display: flex; gap: 1.2rem; align-items: center;
  animation: pop .4s ease-out; position: relative; overflow: hidden;}
.result.Low {background: radial-gradient(circle at 15% 20%, rgba(74,222,154,.22), rgba(74,222,154,.06) 70%); border: 1px solid rgba(74,222,154,.4);}
.result.Medium {background: radial-gradient(circle at 15% 20%, rgba(255,181,71,.24), rgba(255,181,71,.06) 70%); border: 1px solid rgba(255,181,71,.45);}
.result.High {background: radial-gradient(circle at 15% 20%, rgba(255,107,94,.26), rgba(255,107,94,.07) 70%); border: 1px solid rgba(255,107,94,.5);}
.result h2 {font-family: var(--display); font-weight: 600; font-size: 2rem; line-height: 1.05;
  letter-spacing: -0.02em; margin: 0; padding: 0;}
.result.Low h2 {color: #7CF0B8;} .result.Medium h2 {color: #FFCB78;} .result.High h2 {color: #FF9A92;}
.result p {margin: .4rem 0 0; font-size: 1rem; line-height: 1.45; color: var(--text);}
.gauge {width: 108px; height: 108px; flex: none;}
.g-num {font-family: var(--display); font-weight: 600; font-size: 36px; fill: var(--text);}
.g-of {font-size: 11px; font-weight: 600; fill: var(--muted);}
.block h4 {font-family: var(--display); font-weight: 600; font-size: 1.2rem; margin: 1.5rem 0 .6rem;
  padding: 0; color: var(--text);}
.chips {display: flex; flex-wrap: wrap; gap: .5rem;}
.chip {background: var(--glass); border: 1px solid var(--glass-line); border-radius: 999px;
  padding: .4rem .85rem; font-size: .9rem; font-weight: 500;}
.chip b {font-weight: 700; color: var(--lamp); margin-left: .35rem;}
.tips {list-style: none; margin: 0; padding: 0; background: var(--glass); border: 1px solid var(--glass-line);
  border-radius: 20px;}
.tips li {position: relative; padding: .8rem 1rem .8rem 2.3rem; border-bottom: 1px solid var(--glass-line);
  line-height: 1.5; font-size: .96rem;}
.tips li:last-child {border-bottom: 0;}
.tips li::before {content: ""; position: absolute; left: 1rem; top: 1.2rem; width: .55rem; height: .55rem;
  border-radius: 50%; background: var(--lamp); box-shadow: 0 0 0 4px rgba(255,181,71,.2), 0 0 12px var(--lamp);}
.swaps {background: var(--glass); border: 1px solid var(--glass-line); border-radius: 20px; padding: 0 1rem;}
.swap {display: flex; justify-content: space-between; align-items: center; gap: .8rem;
  padding: .8rem 0; border-bottom: 1px solid var(--glass-line); font-size: .96rem; line-height: 1.4;}
.swap:last-child {border-bottom: 0;}
.lvl {padding: .25rem .7rem; border-radius: 999px; font-weight: 700; font-size: .82rem; white-space: nowrap;}
.lvl.Low {background: rgba(74,222,154,.16); color: #7CF0B8;}
.lvl.Medium {background: rgba(255,181,71,.18); color: #FFCB78;}
.lvl.High {background: rgba(255,107,94,.18); color: #FF9A92;}
[data-testid="stCode"] pre, [data-testid="stCode"] code {white-space: pre-wrap !important;
  overflow-wrap: anywhere; font-size: .88rem;}
[data-testid="stCode"] pre {border-radius: 18px; background: rgba(0,0,0,.28) !important; border: 1px solid var(--glass-line);}
.note {color: var(--muted); font-size: .84rem; margin-top: 1.8rem; line-height: 1.55; text-align: center;}
@keyframes pop {from {opacity: 0; transform: translateY(10px) scale(.98);} to {opacity: 1; transform: none;}}
@media (prefers-reduced-motion: reduce) {.result, .glow {animation: none;}}
@media (max-width: 420px) {.hero h1 {font-size: 2.1rem;} .gauge {width: 90px; height: 90px;}
  .result h2 {font-size: 1.65rem;} .result {padding: 1.1rem; gap: 1rem;}}
</style>
"""

# Campus skyline with a clock tower, lit windows, street lamps and a student walking home.
SCENE = (
    '<svg viewBox="0 0 600 170" role="img" aria-label="Campus at night with street lamps and a student walking home">'
    '<circle cx="505" cy="62" r="34" fill="#F3E9D2" opacity=".10"/>'
    '<circle cx="505" cy="62" r="17" fill="#F3E9D2"/><circle cx="512" cy="57" r="15" fill="#3A3585"/>'
    '<g fill="#0B0F2B">'
    '<rect x="0" y="112" width="62" height="58"/><rect x="62" y="96" width="52" height="74"/>'
    '<rect x="122" y="60" width="34" height="110"/><polygon points="120,60 139,36 158,60"/>'
    '<rect x="164" y="102" width="74" height="68"/><rect x="238" y="120" width="52" height="50"/>'
    '<rect x="372" y="104" width="62" height="66"/><rect x="434" y="86" width="48" height="84"/>'
    '<rect x="482" y="110" width="118" height="60"/></g>'
    '<circle cx="139" cy="80" r="9" fill="none" stroke="#FFB547" stroke-width="2"/>'
    '<path d="M139 74 V80 H144" stroke="#FFB547" stroke-width="1.6" fill="none"/>'
    '<g fill="#FFB547" opacity=".9">'
    '<rect x="12" y="124" width="7" height="9"/><rect x="30" y="124" width="7" height="9"/><rect x="46" y="140" width="7" height="9"/>'
    '<rect x="74" y="110" width="7" height="9"/><rect x="92" y="126" width="7" height="9"/><rect x="74" y="142" width="7" height="9"/>'
    '<rect x="178" y="116" width="7" height="9"/><rect x="210" y="116" width="7" height="9"/><rect x="194" y="136" width="7" height="9"/>'
    '<rect x="250" y="134" width="7" height="9"/><rect x="384" y="118" width="7" height="9"/><rect x="408" y="136" width="7" height="9"/>'
    '<rect x="446" y="100" width="7" height="9"/><rect x="462" y="120" width="7" height="9"/><rect x="498" y="124" width="7" height="9"/>'
    '<rect x="540" y="124" width="7" height="9"/><rect x="566" y="140" width="7" height="9"/></g>'
    '<path d="M0 150 Q 150 138 300 148 T 600 140 V170 H0Z" fill="#070A1C"/>'
    '<path d="M-10 164 C 120 142, 220 162, 330 148 S 520 130, 610 142" fill="none" stroke="#FFB547" '
    'stroke-width="2.5" stroke-dasharray="2 8" stroke-linecap="round" opacity=".85"/>'
    '<g><polygon points="86,150 134,150 110,104" fill="#FFB547" opacity=".10"/>'
    '<polygon points="276,152 324,152 300,108" fill="#FFB547" opacity=".10"/>'
    '<polygon points="476,140 524,140 500,98" fill="#FFB547" opacity=".10"/></g>'
    '<g stroke="#6B73AE" stroke-width="2"><line x1="110" y1="152" x2="110" y2="104"/>'
    '<line x1="300" y1="154" x2="300" y2="108"/><line x1="500" y1="142" x2="500" y2="98"/></g>'
    '<g fill="#FFB547"><circle class="glow" cx="110" cy="102" r="16"/><circle class="glow" cx="300" cy="106" r="16"/>'
    '<circle class="glow" cx="500" cy="96" r="16"/><circle cx="110" cy="102" r="4.5"/>'
    '<circle cx="300" cy="106" r="4.5"/><circle cx="500" cy="96" r="4.5"/></g>'
    '<g stroke="#F3E9D2" stroke-width="3.5" stroke-linecap="round" fill="none">'
    '<line x1="140" y1="134" x2="140" y2="146"/><line x1="140" y1="146" x2="136" y2="155"/>'
    '<line x1="140" y1="146" x2="144" y2="155"/></g><circle cx="140" cy="128" r="4" fill="#F3E9D2"/>'
    "</svg>"
)

HERO = (
    '<div class="hero"><h1>Walk home with a plan.</h1>'
    "<p>Check how risky tonight's route is, then tell someone you trust before you leave.</p>"
    f"{SCENE}</div>"
)

LEVELS = {
    "Low": {"ring": "#4ADE9A", "advice": "Looks fine to go. Keep your phone charged."},
    "Medium": {"ring": "#FFB547", "advice": "Go carefully, and tell someone before you leave."},
    "High": {"ring": "#FF6B5E", "advice": "Avoid going alone if you can. Send the alert first."},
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
        mode = st.selectbox("Travelling by", MODES)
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
    """Read browser location, show accuracy and allow manual correction."""

    section(
        "Share your location",
        "Optional. Allow location access, verify the map pin, or enter coordinates manually."
    )

    location = streamlit_geolocation() or {}

    detected_lat = location.get("latitude")
    detected_lon = location.get("longitude")
    accuracy = location.get("accuracy")

    detected_ok = is_valid_coordinates(detected_lat, detected_lon)

    if detected_ok:
        detected_lat = float(detected_lat)
        detected_lon = float(detected_lon)

        st.success("Location detected by your browser.")

        if accuracy is not None:
            try:
                accuracy = float(accuracy)
                st.write(f"Browser-reported accuracy: approximately ±{accuracy:.0f} metres")

                if accuracy > 100:
                    st.warning(
                        "Location accuracy is low. Please verify the map pin before using it."
                    )
            except (ValueError, TypeError):
                st.info("Location accuracy information is unavailable.")
        else:
            st.info("Your browser did not provide an accuracy estimate.")

        st.link_button(
            "Verify detected location in Google Maps",
            maps_link(detected_lat, detected_lon)
        )
    else:
        st.warning(
            "No valid location detected. Allow location permission or enter coordinates manually."
        )

    manual_location = st.checkbox(
        "My detected location is wrong — enter coordinates manually",
        key="manual_location"
    )

    if manual_location:
        st.caption("Enter the latitude and longitude of your correct location.")

        manual_lat = st.text_input(
            "Latitude",
            placeholder="Example: 18.7",
            key="manual_lat"
        )

        manual_lon = st.text_input(
            "Longitude",
            placeholder="Example: 73.6",
            key="manual_lon"
        )

        if manual_lat.strip() and manual_lon.strip():
            try:
                lat = float(manual_lat)
                lon = float(manual_lon)

                if is_valid_coordinates(lat, lon):
                    st.success("Manual location is valid.")

                    st.link_button(
                        "Verify corrected location in Google Maps",
                        maps_link(lat, lon)
                    )

                    return lat, lon

                st.error("Please enter valid latitude and longitude.")
            except ValueError:
                st.error("Coordinates must contain numbers.")

        return None

    if detected_ok:
        st.info("Use the detected location only if the Google Maps pin is correct.")
        return detected_lat, detected_lon

    return None


def gauge_svg(score, colour):
    circumference = 2 * math.pi * 44
    arc = ""
    if score > 0:
        dash = circumference * score / MAX_SCORE
        arc = (f'<circle cx="55" cy="55" r="44" fill="none" stroke="{colour}" stroke-width="9" '
               f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {circumference:.1f}" '
               f'transform="rotate(-90 55 55)" style="filter: drop-shadow(0 0 5px {colour});"/>')
    return (
        f'<svg class="gauge" viewBox="0 0 110 110" role="img" aria-label="Score {score} of {MAX_SCORE}">'
        '<circle cx="55" cy="55" r="44" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="9"/>'
        f'{arc}<text x="55" y="60" text-anchor="middle" class="g-num">{score}</text>'
        f'<text x="55" y="78" text-anchor="middle" class="g-of">of {MAX_SCORE}</text></svg>'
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
        st.markdown(f'<div class="block"><h4>Ways to lower your risk</h4><div class="swaps">{rows}</div></div>',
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

    place = escape(clean_text(journey["destination"]))
    st.markdown(
        f'<p class="trip-line">To <b>{place}</b> · {journey["travel_time"].strftime("%H:%M")} to '
        f'{journey["reach_by"].strftime("%H:%M")} · {format_duration(minutes)}</p>',
        unsafe_allow_html=True,
    )
    show_risk_level(result)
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
