"""
Streamlit version of MadaAgain.
Run locally:  streamlit run streamlit_app.py
Deploy:       push to GitHub → share.streamlit.io (no secrets needed — Open-Meteo is free)
Uses Open-Meteo (open-meteo.com) — free, no API key required.
"""
import random
import time

import requests
import streamlit as st

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="MadaAgain", page_icon="🎲", layout="centered")
st.title("MadaAgain")
st.caption("Dice & Weather Demo — Streamlit edition")

FACES = {1: "⚀", 2: "⚁", 3: "⚂", 4: "⚃", 5: "⚄", 6: "⚅"}


def dice_html(a: int, b: int) -> str:
    return (
        f"<p style='text-align:center;font-size:5.5rem;line-height:1;margin:0.5rem 0'>"
        f"{FACES[a]}&ensp;{FACES[b]}"
        f"</p>"
    )


# ── Dice Roller ───────────────────────────────────────────────────────────────
st.header("🎲 Dice Roller")

if "d1" not in st.session_state:
    st.session_state.d1 = 1
    st.session_state.d2 = 1
    st.session_state.rolled = False

dice_slot = st.empty()
result_slot = st.empty()

dice_slot.markdown(dice_html(st.session_state.d1, st.session_state.d2), unsafe_allow_html=True)
if st.session_state.rolled:
    total = st.session_state.d1 + st.session_state.d2
    result_slot.markdown(
        f"<p style='text-align:center;font-size:1.3rem'>"
        f"{st.session_state.d1} + {st.session_state.d2} = <b style='color:#e53e3e'>{total}</b>"
        f"</p>",
        unsafe_allow_html=True,
    )

btn_label = "Roll Again" if st.session_state.rolled else "Roll Dice"
if st.button(btn_label):
    final_d1, final_d2 = random.randint(1, 6), random.randint(1, 6)
    result_slot.empty()
    for _ in range(16):
        dice_slot.markdown(
            dice_html(random.randint(1, 6), random.randint(1, 6)),
            unsafe_allow_html=True,
        )
        time.sleep(0.08)
    dice_slot.markdown(dice_html(final_d1, final_d2), unsafe_allow_html=True)
    st.session_state.d1 = final_d1
    st.session_state.d2 = final_d2
    st.session_state.rolled = True
    time.sleep(0.15)
    st.rerun()

st.divider()

# ── Weather ───────────────────────────────────────────────────────────────────
st.header("🌤 Weather")

WMO_DESCRIPTIONS = {
    0: "Clear Sky", 1: "Mainly Clear", 2: "Partly Cloudy", 3: "Overcast",
    45: "Foggy", 48: "Rime Fog",
    51: "Light Drizzle", 53: "Moderate Drizzle", 55: "Dense Drizzle",
    61: "Slight Rain", 63: "Moderate Rain", 65: "Heavy Rain",
    71: "Slight Snow", 73: "Moderate Snow", 75: "Heavy Snow", 77: "Snow Grains",
    80: "Slight Showers", 81: "Moderate Showers", 82: "Violent Showers",
    85: "Slight Snow Showers", 86: "Heavy Snow Showers",
    95: "Thunderstorm", 96: "Thunderstorm with Hail", 99: "Thunderstorm with Heavy Hail",
}

city = st.text_input("City name", placeholder="London, Tokyo, New York…")

if st.button("Get Temperature") and city.strip():
    with st.spinner("Fetching weather…"):
        try:
            geo = requests.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={"name": city.strip(), "count": 1, "language": "en", "format": "json"},
                timeout=6,
            ).json()
            results = geo.get("results")
            if not results:
                st.error(f'City **"{city}"** not found. Check the spelling.')
            else:
                r = results[0]
                lat, lon = r["latitude"], r["longitude"]
                name = r["name"]
                country = r.get("country_code", "").upper()

                wx = requests.get(
                    "https://api.open-meteo.com/v1/forecast",
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code",
                    },
                    timeout=6,
                ).json()
                cur = wx["current"]
                temp_c = round(cur["temperature_2m"], 1)
                feels_c = round(cur["apparent_temperature"], 1)
                temp_f = round(temp_c * 9 / 5 + 32, 1)
                humidity = cur.get("relative_humidity_2m", "—")
                desc = WMO_DESCRIPTIONS.get(cur.get("weather_code", 0), "Unknown")

                st.success(f"**{name}, {country}** — {desc}")
                c1, c2, c3 = st.columns(3)
                c1.metric("Temperature", f"{temp_c} °C", f"{temp_f} °F")
                c2.metric("Feels Like", f"{feels_c} °C")
                c3.metric("Humidity", f"{humidity} %")
        except requests.exceptions.Timeout:
            st.error("Request timed out. Please try again.")
        except Exception as exc:
            st.error(f"Unexpected error: {exc}")
