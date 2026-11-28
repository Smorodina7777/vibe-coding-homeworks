import argparse
from datetime import datetime

import psycopg2

from backend import (check_table_availability, create_booking, create_table,
                     create_tables, create_user, get_all_bookings)
from models import Booking, Table, User


def main():
    parser = argparse.ArgumentParser(description="Бронирование столиков")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("init")
    commands.add_parser("list")
    user = commands.add_parser("user")
    user.add_argument("name")
    table = commands.add_parser("table")
    table.add_argument("number", type=int)
    table.add_argument("seats", type=int)
    for action in ("book", "check"):
        command = commands.add_parser(action)
        command.add_argument("user_id", type=int)
        command.add_argument("table_id", type=int)
        command.add_argument("starts_at", type=datetime.fromisoformat)
        command.add_argument("ends_at", type=datetime.fromisoformat)
    args = parser.parse_args()
    try:
        if args.action == "init":
            create_tables()
            print("Таблицы готовы.")
        elif args.action == "user":
            print("ID пользователя:", create_user(User(args.name)))
        elif args.action == "table":
            print("ID стола:", create_table(Table(args.number, args.seats)))
        elif args.action == "list":
            for booking_id, name, number, start, end in get_all_bookings():
                print(f"{booking_id}. {name} | стол {number} | {start:%Y-%m-%d %H:%M} - {end:%H:%M}")
        else:
            booking = Booking(args.user_id, args.table_id, args.starts_at, args.ends_at)
            if args.action == "check":
                print("Стол свободен." if check_table_availability(booking) else "Стол занят.")
            else:
                print("ID бронирования:", create_booking(booking))
    except (psycopg2.Error, ValueError) as error:
        print(f"Ошибка: {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
