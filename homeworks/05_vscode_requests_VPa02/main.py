from datetime import datetime

import requests


API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"


def get_currency_rates() -> dict:
    """Получить актуальные курсы валют из открытого API."""
    response = requests.get(API_URL, timeout=15)
    print(f"Статус ответа: {response.status_code}")
    response.raise_for_status()
    return response.json()


def main() -> None:
    try:
        data = get_currency_rates()
        rate_date = datetime.fromisoformat(data["Date"]).strftime("%d.%m.%Y %H:%M")
        usd = data["Valute"]["USD"]
        eur = data["Valute"]["EUR"]

        print(f"Дата курса: {rate_date}")
        print(f"{usd['Name']}: {usd['Value']:.2f} руб.")
        print(f"{eur['Name']}: {eur['Value']:.2f} руб.")
    except requests.RequestException as error:
        print(f"Не удалось получить данные: {error}")
    except (KeyError, TypeError, ValueError) as error:
        print(f"API вернул данные в неожиданном формате: {error}")


if __name__ == "__main__":
    main()
