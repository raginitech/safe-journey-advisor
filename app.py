
    if detected_ok:
        st.info("Use the detected location only if the Google Maps pin is correct.")
        return float(detected_lat), float(detected_lon)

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
