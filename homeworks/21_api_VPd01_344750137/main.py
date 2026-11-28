import json
from urllib.error import URLError

from http_client import get


def country_info(code):
    code = code.strip().upper()
    if len(code) != 2 or not code.isascii() or not code.isalpha():
        raise ValueError("Введи двухбуквенный код, например DE")
    data = get(f"https://api.worldbank.org/v2/country/{code}", {"format": "json"})
    if not isinstance(data, list) or len(data) < 2 or not data[1]:
        raise ValueError("Страна не найдена")
    country = data[1][0]
    return country["name"], country["capitalCity"], country["region"]["value"]


def main():
    while True:
        print("\n1. GET по URL\n2. Страна\n3. Случайная собака\n0. Выход")
        try:
            command = input("Пункт меню: ").strip()
            if command == "0":
                return
            if command == "1":
                print(json.dumps(get(input("URL: ").strip()), ensure_ascii=False, indent=2))
            elif command == "2":
                name, capital, region = country_info(input("Код страны: "))
                print(f"Страна: {name}\nСтолица: {capital or 'нет данных'}\nРегион: {region}")
            elif command == "3":
                data = get("https://dog.ceo/api/breeds/image/random")
                if data.get("status") != "success":
                    raise ValueError("API не вернул изображение")
                print(data["message"])
            else:
                print("Выбери пункт от 0 до 3")
        except EOFError:
            return
        except (URLError, TimeoutError, ValueError, KeyError) as error:
            print(f"Ошибка запроса: {error}")


if __name__ == "__main__":
    main()
