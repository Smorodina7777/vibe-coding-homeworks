import asyncio
import os
from decimal import InvalidOperation
from pathlib import Path

import requests
from aiogram import Bot, Dispatcher, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from dotenv import load_dotenv

from rates import convert
from trips import get_trip, record_trip

router = Router()


@router.message(Command("start", "balance"))
async def show_trip(message: Message):
    trip = get_trip(message.from_user.id)
    current = f"{trip[0]}: {trip[2]:.2f} {trip[1]}" if trip else "Поездки пока нет."
    await message.answer(current + "\n"
                         "/newtrip Берлин EUR 300 - сохранить поездку\n"
                         "/convert 25 EUR USD - пересчитать сумму\n"
                         "/balance - посмотреть бюджет")


@router.message(Command("newtrip"))
async def newtrip(message: Message, command: CommandObject):
    try:
        destination, currency, balance = (command.args or "").rsplit(maxsplit=2)
        record_trip(message.from_user.id, destination, currency, balance.replace(",", "."))
    except (ValueError, InvalidOperation):
        await message.answer("Формат: /newtrip Берлин EUR 300")
        return
    await message.answer("Поездка сохранена. Посмотреть бюджет: /balance")


@router.message(Command("convert"))
async def convert_command(message: Message, command: CommandObject):
    try:
        value, source, target = (command.args or "").split()
        result = await asyncio.to_thread(convert, value.replace(",", "."), source, target)
    except (ValueError, InvalidOperation):
        await message.answer("Формат: /convert 25 EUR USD. Используй коды валют из трех букв.")
        return
    except requests.RequestException:
        await message.answer("Сервис курсов сейчас недоступен.")
        return
    await message.answer(f"{value} {source.upper()} = {result:.2f} {target.upper()}")


async def main():
    load_dotenv(Path(__file__).with_name(".env"))
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("Добавь BOT_TOKEN в локальный .env.")
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    async with Bot(token=token) as bot:
        await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
