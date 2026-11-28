import asyncio
import logging
import os
from pathlib import Path

import aiohttp
from dotenv import load_dotenv
from vkbottle import Keyboard, Text
from vkbottle.bot import Bot, Message

from dialogues import Dialogues, MODES

API = "https://api.proxyapi.ru/v1/chat/completions"
MENU = "Выбери режим нового диалога или открой «Мои диалоги». Чтобы продолжить старый: «Диалог 1»."


async def ask(session, key, model, mode, history, question):
    messages = [{"role": "system", "content": "Ты учебный помощник. " + MODES[mode]},
                *history, {"role": "user", "content": question}]
    async with session.post(API, headers={"Authorization": f"Bearer {key}"},
                            json={"model": model, "messages": messages, "max_completion_tokens": 180}) as response:
        response.raise_for_status()
        text = (await response.json())["choices"][0]["message"]["content"]
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Пустой ответ")
        return text.strip()


def main():
    load_dotenv(Path(__file__).with_name(".env"))
    token = os.getenv("VK_TOKEN", "").strip()
    key = os.getenv("PROXYAPI_KEY", "").strip()
    model = os.getenv("AI_MODEL", "openai/gpt-4o-mini")
    allow = {int(x.strip()) for x in os.getenv("VK_TEST_USERS", "").split(",") if x.strip()}
    if not token or not key or not allow:
        raise SystemExit("Укажи VK_TOKEN, PROXYAPI_KEY и VK_TEST_USERS в локальном .env.")
    bot, store, locks = Bot(token=token), Dialogues(), {}
    kb = Keyboard(one_time=False)
    for mode in MODES:
        kb.add(Text(mode))
    kb.row().add(Text("Мои диалоги"))
    keyboard = kb.get_json()

    @bot.on.message()
    async def handle(message: Message):
        user = message.from_id
        if message.peer_id != user or user not in allow:
            return
        text = (message.text or "").strip()
        async with locks.setdefault(user, asyncio.Lock()):
            if text.casefold() in {"начать", "меню", "главное меню", "/start"}:
                answer = MENU
            elif text in MODES:
                answer = f"Диалог №{store.new(user, text)} создан. Режим: {text}. Задай вопрос."
            elif text == "Мои диалоги":
                answer = "\n".join(f"Диалог {i}: {mode}" for i, mode in store.list(user)) or "Диалогов пока нет."
            elif text.casefold().startswith("диалог "):
                _, num = text.split(maxsplit=1)
                answer = "Диалог открыт." if num.isascii() and num.isdigit() and len(num) < 12 and store.select(user, int(num)) else "Диалог не найден."
            elif len(text) > 1000:
                answer = "Сократи сообщение до 1000 символов."
            elif text and (current := store.active(user)):
                dialog, mode = current
                try:
                    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=35)) as session:
                        answer = await ask(session, key, model, mode, store.history(user, dialog), text)
                    store.append(user, dialog, text, answer)
                except (aiohttp.ClientError, TimeoutError, ValueError, TypeError, KeyError, IndexError) as error:
                    logging.warning("Ошибка ProxyAPI: %s", type(error).__name__)
                    answer = "Не удалось получить ответ модели. Попробуй позже."
            else:
                answer = MENU
        await message.answer(answer, keyboard=keyboard)

    bot.run()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
