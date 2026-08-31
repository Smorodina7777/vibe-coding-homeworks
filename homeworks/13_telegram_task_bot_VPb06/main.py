"""Telegram-бот для хранения задач команды."""

import asyncio
import csv
import os
from pathlib import Path

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, Message
from dotenv import load_dotenv

from database import add_task, get_tasks, init_db

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN", "")
dp = Dispatcher()


def user_key(message: Message) -> str:
    """Возвращает идентификатор пользователя для разделения его задач."""
    return str(message.from_user.id)


@dp.message(Command("start"))
async def start(message: Message) -> None:
    """Приветствует пользователя и объясняет команды."""
    await message.answer("Привет! Я храню задачи. Используйте /add, /list и /list_csv.")


@dp.message(Command("add"))
async def add_command(message: Message) -> None:
    """Просит пользователя прислать текст новой задачи."""
    await message.answer("Напишите текст задачи следующим сообщением.")


@dp.message(F.text & ~F.text.startswith("/"))
async def save_text_task(message: Message) -> None:
    """Сохраняет обычное текстовое сообщение как новую задачу."""
    add_task(message.text, user_key(message))
    await message.answer("Задача сохранена. Посмотреть список: /list")


@dp.message(Command("list"))
async def list_command(message: Message) -> None:
    """Показывает все задачи пользователя."""
    tasks = get_tasks(user_key(message))
    if not tasks:
        await message.answer("Список задач пока пуст. Добавьте первую через /add.")
        return
    text = "\n".join(f"{task_id}. {task_text} [{status}]" for task_id, task_text, _, status, _ in tasks)
    await message.answer("Ваши задачи:\n" + text)


@dp.message(Command("list_csv"))
async def list_csv_command(message: Message) -> None:
    """Формирует CSV-файл со статусом и категорией и отправляет его пользователю."""
    tasks = get_tasks(user_key(message))
    if not tasks:
        await message.answer("Экспортировать пока нечего.")
        return
    output = Path("tasks_export.csv")
    with output.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Задача", "Создана", "Статус", "Категория"])
        writer.writerows(tasks)
    await message.answer_document(BufferedInputFile(output.read_bytes(), filename="tasks.csv"))
    output.unlink(missing_ok=True)


async def main() -> None:
    """Инициализирует базу и запускает бота."""
    if not TOKEN:
        raise RuntimeError("Добавьте токен в файл .env: BOT_TOKEN=...")
    init_db()
    bot = Bot(TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
