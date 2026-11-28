from decimal import Decimal

import requests

from trips import amount, currency_code


def convert(value, source, target):
    source, target = currency_code(source), currency_code(target)
    value = amount(value)
    response = requests.get(f"https://open.er-api.com/v6/latest/{source}", timeout=10)
    response.raise_for_status()
    data = response.json(parse_float=Decimal)
    if data.get("result") != "success" or data.get("base_code") != source:
        raise ValueError("Курсы для исходной валюты недоступны.")
    rate = data.get("rates", {}).get(target)
    if rate is None:
        raise ValueError("Целевая валюта не найдена.")
    return (value * Decimal(str(rate))).quantize(Decimal("0.01"))
