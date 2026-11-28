import json
from urllib.parse import urlencode
from urllib.request import urlopen


def get_json(endpoint, **params):
    with urlopen(f"{endpoint}?{urlencode(params)}", timeout=12) as response:
        return json.load(response)


def forecast(city):
    places = get_json(
        "https://geocoding-api.open-meteo.com/v1/search",
        name=city, language="ru", count=1,
    ).get("results", [])
    if not places:
        raise ValueError(f"Город не найден: {city}")

    place = places[0]
    data = get_json(
        "https://api.open-meteo.com/v1/forecast",
        latitude=place["latitude"], longitude=place["longitude"],
        current="temperature_2m,apparent_temperature,wind_speed_10m",
        daily="temperature_2m_min,temperature_2m_max,precipitation_probability_max",
        forecast_days=3, timezone="auto",
    )
    name = ", ".join(filter(None, (place["name"], place.get("country"))))
    return name, data["current"], data["daily"]
