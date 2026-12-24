
import os
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# Read API key securely
try:
    API_KEY = st.secrets["OPENWEATHER_KEY"]
except Exception:
    API_KEY = os.getenv("OPENWEATHER_KEY")

CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"

st.set_page_config(
    page_title="Live Weather App",
    page_icon="🌦️",
    layout="centered"
)

st.title("🌦️ Live Weather Forecast")
st.write("Get real-time weather information for any city.")

city = st.text_input(
    "Enter City Name",
    placeholder="Example: Mumbai"
)

if st.button("Get Weather", type="primary"):

    if not city.strip():
        st.warning("Please enter a city name.")

    elif not API_KEY:
        st.error("API key is missing. Check your secrets.")

    else:
        params = {
            "q": city.strip(),
            "appid": API_KEY,
            "units": "metric"
        }

        try:
            response = requests.get(
                CURRENT_URL,
                params=params,
                timeout=10
            )

            if response.status_code == 404:
                st.error("City not found. Try another city.")

            elif response.status_code == 401:
                st.error("Invalid API key or key not activated.")

            else:
                response.raise_for_status()
                data = response.json()

                st.success(
                    f"Weather in {data['name']}, "
                    f"{data['sys']['country']}"
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.metric(
                        "Temperature",
                        f"{data['main']['temp']} °C"
                    )

                with col2:
                    st.metric(
                        "Humidity",
                        f"{data['main']['humidity']}%"
                    )

                st.subheader("🌤️ Current Conditions")

                weather = data["weather"][0]

                st.write(
                    "Description:",
                    weather["description"].title()
                )

                st.write(
                    "Feels Like:",
                    f"{data['main']['feels_like']} °C"
                )

                st.write(
                    "Wind Speed:",
                    f"{data.get('wind', {}).get('speed', 'N/A')} m/s"
                )

                # Five-day forecast
                st.subheader("📅 Five-Day Forecast")

                forecast_response = requests.get(
                    FORECAST_URL,
                    params=params,
                    timeout=10
                )

                forecast_response.raise_for_status()
                forecast_data = forecast_response.json()

                daily = {}

                for item in forecast_data.get("list", []):
                    date, time = item["dt_txt"].split(" ")

                    if date not in daily and time >= "12:00:00":
                        daily[date] = item

                for date, item in list(daily.items())[:5]:
                    temp = item["main"]["temp"]
                    desc = item["weather"][0]["description"]

                    st.write(
                        f"**{date}** — {temp} °C — "
                        f"{desc.title()}"
                    )

        except requests.exceptions.RequestException:
            st.error("Network or API error. Please try again.")

st.divider()
st.caption("Developed using Python and OpenWeather API")
