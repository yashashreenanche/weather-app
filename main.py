
import os
import requests
from dotenv import load_dotenv
from datetime import datetime

# Load API key from .env file
load_dotenv()

API_KEY = os.getenv("OPENWEATHER_KEY")

# API URLs
CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"


# Function to get current weather
def get_weather(city):

    if not API_KEY:
        print("API key missing! Check your .env file.")
        return None

    params = {
        "q": city,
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
            print("City not found! Please try another city.")
            return None

        if response.status_code == 401:
            print("Invalid API key or key not activated yet.")
            return None

        response.raise_for_status()

        return response.json()

    except requests.exceptions.Timeout:
        print("Request timed out. Try again.")

    except requests.exceptions.RequestException as e:
        print("Network or API error:", e)

    return None


# Function to display current weather
def display_weather(data):

    print("\n" + "=" * 45)
    print("             LIVE WEATHER REPORT")
    print("=" * 45)

    city = data.get("name", "Unknown")
    country = data.get("sys", {}).get("country", "")

    main = data.get("main", {})
    weather = data.get("weather", [{}])[0]
    wind = data.get("wind", {})

    temperature = main.get("temp", "N/A")
    feels_like = main.get("feels_like", "N/A")
    humidity = main.get("humidity", "N/A")
    description = weather.get("description", "N/A")
    wind_speed = wind.get("speed", "N/A")

    print(f"City          : {city}, {country}")
    print(f"Temperature   : {temperature} °C")
    print(f"Feels Like    : {feels_like} °C")
    print(f"Humidity      : {humidity}%")
    print(f"Weather       : {description.title()}")
    print(f"Wind Speed    : {wind_speed} m/s")

    print("=" * 45)


# Function to get five-day forecast
def get_forecast(city):

    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    try:
        response = requests.get(
            FORECAST_URL,
            params=params,
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        print("\n             FIVE DAY FORECAST")
        print("-" * 65)
        print(f"{'DATE':<15}{'TIME':<12}{'TEMP':<12}{'WEATHER'}")
        print("-" * 65)

        daily_data = {}

        for item in data.get("list", []):

            date = item["dt_txt"].split(" ")[0]

            # Select one forecast around noon per day
            if date not in daily_data:
                hour = int(item["dt_txt"].split(" ")[1][:2])

                if hour >= 12:
                    daily_data[date] = item

        # Display up to five forecast days
        for date, item in list(daily_data.items())[:5]:

            forecast_date = datetime.strptime(
                date, "%Y-%m-%d"
            ).strftime("%d-%m-%Y")

            time = item["dt_txt"].split(" ")[1]

            temp = item.get("main", {}).get("temp", "N/A")

            description = item.get(
                "weather", [{}]
            )[0].get("description", "N/A")

            print(
                f"{forecast_date:<15}"
                f"{time:<12}"
                f"{str(temp) + ' C':<12}"
                f"{description.title()}"
            )

        print("-" * 65)

        if not daily_data:
            print("Forecast data unavailable.")

    except requests.exceptions.RequestException as e:
        print("Could not fetch forecast:", e)


# Main application
def main():

    print("\n" + "*" * 45)
    print("       WELCOME TO WEATHER APP")
    print("*" * 45)

    while True:

        city = input(
            "\nEnter city name (press Enter to exit): "
        ).strip()

        if not city:
            print("\nThank you for using Weather App!")
            break

        weather_data = get_weather(city)

        if weather_data:

            display_weather(weather_data)

            get_forecast(city)


if __name__ == "__main__":
    main()
