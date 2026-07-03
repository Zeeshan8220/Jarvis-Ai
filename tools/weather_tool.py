import requests
from datetime import datetime
from config import DEFAULT_CITY, USER_NAME

_WTTR = "https://wttr.in"


def get_weather(city: str = None) -> str:
    city = city or DEFAULT_CITY
    try:
        r = requests.get(
            f"{_WTTR}/{city}",
            params={"format": "j1"},
            timeout=10
        )
        d = r.json()
        cc = d["current_condition"][0]
        temp = cc["temp_C"]
        feels = cc["FeelsLikeC"]
        hum = cc["humidity"]
        wind = cc["windspeedKmph"]
        desc = cc["weatherDesc"][0]["value"]
        return (
            f"Weather in {city}: {desc}. "
            f"Temperature {temp}°C, feels like {feels}°C. "
            f"Humidity {hum}%, wind {wind} km/h, {USER_NAME}."
        )
    except Exception as e:
        return f"Could not fetch weather for {city}, {USER_NAME}. {e}"


def get_forecast(city: str = None, days: int = 3) -> str:
    city = city or DEFAULT_CITY
    try:
        r = requests.get(
            f"{_WTTR}/{city}",
            params={"format": "j1"},
            timeout=10
        )
        data = r.json()
        forecasts = data.get("weather", [])
        if not forecasts:
            return f"Could not get forecast for {city}, {USER_NAME}."
        lines = [f"{days}-day forecast for {city}, {USER_NAME}:\n"]
        for i, day in enumerate(forecasts[:days], 1):
            date = day["date"]
            hi = day["maxtempC"]
            lo = day["mintempC"]
            desc = day["hourly"][0]["weatherDesc"][0]["value"]
            lines.append(f"{i}. {date}: {desc}, {lo}–{hi}°C")
        return "\n".join(lines)
    except Exception as e:
        return f"Could not fetch forecast, {USER_NAME}. {e}"
