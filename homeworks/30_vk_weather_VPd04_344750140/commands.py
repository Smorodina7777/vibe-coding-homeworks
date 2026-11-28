from weather_api import forecast

BUTTONS = {
    "Погода": "Напиши «Погода Берлин».",
    "Прогноз": "Напиши «Прогноз Берлин». Покажу прогноз на 3 дня.",
    "Сравнить": "Напиши «Сравнить Берлин; Париж».",
}


def reply(text):
    parts = text.strip().split(maxsplit=1)
    action = parts[0].capitalize() if parts else ""
    if action not in BUTTONS:
        return "Выбери кнопку: Погода, Прогноз или Сравнить."
    if len(parts) == 1:
        return BUTTONS[action]
    city = parts[1].strip()

    if action == "Сравнить":
        cities = [name.strip() for name in city.split(";")]
        if len(cities) != 2 or not all(2 <= len(name) <= 100 for name in cities):
            return BUTTONS[action]
        first, second = [forecast(name) for name in cities]
        a, b = [item[1]["temperature_2m"] for item in (first, second)]
        message = f"{first[0]}: {a:g} °C\n{second[0]}: {b:g} °C\nРазница: {abs(a-b):.1f} °C"
    else:
        if not 2 <= len(city) <= 100:
            return BUTTONS[action]
        name, current, daily = forecast(city)
        if action == "Погода":
            message = (
                f"{name}: {current['temperature_2m']:g} °C"
                f"\nОщущается как {current['apparent_temperature']:g} °C"
                f"\nВетер: {current['wind_speed_10m']:g} км/ч"
            )
        else:
            rows = zip(daily["time"], daily["temperature_2m_min"],
                       daily["temperature_2m_max"], daily["precipitation_probability_max"])
            message = name + "\n" + "\n".join(
                f"{day}: от {low:g} до {high:g} °C, осадки {rain}%" for day, low, high, rain in rows
            )
    return message + "\nДанные: Open-Meteo (open-meteo.com)"


if __name__ == "__main__":
    import sys
    print(reply(" ".join(sys.argv[1:])))
