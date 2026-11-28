import asyncio
import logging
import os
from pathlib import Path
from urllib.error import URLError

from dotenv import load_dotenv
from vkbottle import Keyboard, KeyboardButtonColor, Text
from vkbottle.bot import Bot, Message

from commands import BUTTONS, reply


def main():
    load_dotenv(Path(__file__).with_name(".env"))
    token = os.getenv("VK_TOKEN")
    if not token:
        raise SystemExit("Добавь VK_TOKEN в .env (по образцу .env.example).")

    bot = Bot(token=token)
    keyboard = Keyboard(one_time=False)
    for button in BUTTONS:
        keyboard.add(Text(button), color=KeyboardButtonColor.PRIMARY)
    layout = keyboard.get_json()

    @bot.on.message()
    async def answer(message: Message):
        try:
            result = await asyncio.to_thread(reply, message.text or "")
        except ValueError as exc:
            result = str(exc)
        except (URLError, TimeoutError, KeyError, TypeError):
            result = "Не удалось получить погоду. Попробуй еще раз чуть позже."
        await message.answer(result, keyboard=layout)

    logging.basicConfig(level=logging.INFO)
    bot.run()


if __name__ == "__main__":
    main()
