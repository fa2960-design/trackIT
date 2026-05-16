"""Location lookup and current weather service using Open-Meteo."""

from typing import Dict, Optional
from urllib.parse import urlencode
from urllib.request import Request, urlopen
import json

import streamlit as st


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Thunderstorm with heavy hail",
}


def _get_json(url: str, params: Dict) -> Dict:
    request = Request(
        f"{url}?{urlencode(params)}",
        headers={"User-Agent": "trackIT student weather widget"},
    )
    with urlopen(request, timeout=6) as response:
        return json.loads(response.read().decode("utf-8"))


def _pick_best_location(results: list, country: str) -> Optional[Dict]:
    if not results:
        return None

    country_lower = country.strip().lower()
    for result in results:
        if result.get("country", "").lower() == country_lower:
            return result

    for result in results:
        if country_lower in result.get("country", "").lower():
            return result

    return results[0]


@st.cache_data(ttl=1800, show_spinner=False)
def get_current_weather(country: str, city: str) -> Dict:
    """Return current weather for a user-provided country and city."""
    if not country.strip() or not city.strip():
        return {"ok": False, "message": "Enter a country and city to see local weather."}

    try:
        location_data = _get_json(
            GEOCODING_URL,
            {"name": f"{city}, {country}", "count": 10, "language": "en", "format": "json"},
        )
        location = _pick_best_location(location_data.get("results", []), country)
        if not location:
            return {"ok": False, "message": "I could not find that location. Try a nearby major city."}

        weather_data = _get_json(
            FORECAST_URL,
            {
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
                "timezone": "auto",
            },
        )
        current = weather_data.get("current", {})
        code = int(current.get("weather_code", -1))
        location_name = ", ".join(
            value
            for value in [
                location.get("name"),
                location.get("admin1"),
                location.get("country"),
            ]
            if value
        )

        return {
            "ok": True,
            "location": location_name,
            "condition": WEATHER_CODES.get(code, "Current conditions available"),
            "temperature": current.get("temperature_2m"),
            "feels_like": current.get("apparent_temperature"),
            "humidity": current.get("relative_humidity_2m"),
            "wind_speed": current.get("wind_speed_10m"),
            "precipitation": current.get("precipitation"),
            "time": current.get("time", ""),
        }
    except Exception:
        return {
            "ok": False,
            "message": "Weather is temporarily unavailable. Your saved location will be retried automatically.",
        }
