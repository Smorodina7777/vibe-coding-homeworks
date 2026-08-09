import asyncio
import logging
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Any

import aiohttp
from dotenv import load_dotenv
from vkbottle import API
from vkbottle.bot import Bot, Message
from vkbottle.http import AiohttpClient

load_dotenv()

VK_TOKEN = os.getenv('VK_TOKEN')
PROXYAPI_KEY = os.getenv('PROXYAPI_KEY')
AI_MODEL = os.getenv("AI_MODEL", "gpt-4.1-mini")
PROXYAPI_URL = "https://api.proxyapi.ru/openai/v1/chat/completions"
DISABLE_SSL_VERIFY = os.getenv("DISABLE_SSL_VERIFY", "0") == "1"

if not VK_TOKEN or not PROXYAPI_KEY:
    raise RuntimeError(
        "Заполните VK_TOKEN и PROXYAPI_KEY в файле .env "
        "(пример находится в .env.example)."
    )


class ConfigurableHttpClient(AiohttpClient):
    """HTTP-клиент VKBottle с явной настройкой проверки SSL."""

    @asynccontextmanager
    async def request(
        self,
        url: str,
        method: str = "GET",
        data: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> AsyncGenerator[aiohttp.ClientResponse]:
        if DISABLE_SSL_VERIFY:
            kwargs.setdefault("ssl", False)
        async with super().request(url, method, data, **kwargs) as response:
            yield response


api = API(VK_TOKEN, http_client=ConfigurableHttpClient())
bot = Bot(api=api)
logger = logging.getLogger(__name__)


async def generate_ai_response(prompt: str) -> str:
    """Получить ответ AI через OpenAI-совместимый API ProxyAPI."""
    headers = {
        "Authorization": f"Bearer {PROXYAPI_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": AI_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Ты дружелюбный помощник сообщества ВКонтакте. "
                    "Отвечай по-русски, понятно и кратко."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 500,
    }

    timeout = aiohttp.ClientTimeout(total=60)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(
                PROXYAPI_URL,
                json=payload,
                headers=headers,
                ssl=False if DISABLE_SSL_VERIFY else None,
            ) as response:
                data = await response.json(content_type=None)
                if response.status != 200:
                    logger.error("ProxyAPI error %s: %s", response.status, data)
                    return "Не получилось обратиться к нейросети. Попробуйте чуть позже."
                return data["choices"][0]["message"]["content"].strip()
    except (aiohttp.ClientError, asyncio.TimeoutError, KeyError, IndexError) as error:
        logger.exception("Ошибка при обращении к ProxyAPI: %s", error)
        return "Не получилось получить ответ нейросети. Попробуйте чуть позже."


@bot.on.message()
async def handle_message(message: Message):
    user_text = (message.text or "").strip()
    if not user_text:
        await message.answer("Напишите текстовый вопрос, и я постараюсь помочь.")
        return

    ai_response = await generate_ai_response(user_text)
    await message.answer(ai_response)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )
    print(f"VK-бот запущен. AI-модель: {AI_MODEL}")
    if DISABLE_SSL_VERIFY:
        logger.warning(
            "Проверка SSL отключена из-за ошибки сертификатов Windows. "
            "Используйте этот режим только на доверенном подключении."
        )
    bot.run_forever()
