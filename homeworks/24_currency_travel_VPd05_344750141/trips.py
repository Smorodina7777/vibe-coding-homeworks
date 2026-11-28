import sqlite3
from contextlib import closing
from decimal import Decimal
from pathlib import Path

DB = Path(__file__).with_name("trips.db")


def currency_code(value):
    code = value.strip().upper()
    if len(code) != 3 or not code.isascii() or not code.isalpha():
        raise ValueError("Нужен трехбуквенный код валюты.")
    return code


def amount(value):
    number = Decimal(str(value))
    if not number.is_finite() or number < 0:
        raise ValueError("Сумма должна быть конечной и неотрицательной.")
    return number


def record_trip(user_id, destination, currency, balance, db=DB):
    destination = destination.strip()
    if not destination:
        raise ValueError("Укажи место поездки.")
    currency = currency_code(currency)
    balance = amount(balance)
    with closing(sqlite3.connect(db)) as connection, connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS trips (
            user_id INTEGER PRIMARY KEY, destination TEXT NOT NULL,
            currency TEXT NOT NULL, balance TEXT NOT NULL
        )""")
        connection.execute("""INSERT INTO trips VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET destination=excluded.destination,
                currency=excluded.currency, balance=excluded.balance""",
            (user_id, destination, currency, str(balance)))


def get_trip(user_id, db=DB):
    if not Path(db).exists():
        return None
    with closing(sqlite3.connect(db)) as connection:
        row = connection.execute(
            "SELECT destination, currency, balance FROM trips WHERE user_id=?",
            (user_id,),
        ).fetchone()
    return (row[0], row[1], Decimal(row[2])) if row else None
