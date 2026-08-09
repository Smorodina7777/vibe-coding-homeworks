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

from keyboards import main_keyboard, services_keyboard
from services import SERVICES, price_list


load_dotenv()
VK_TOKEN = os.getenv("VK_TOKEN")
DISABLE_SSL_VERIFY = os.getenv("DISABLE_SSL_VERIFY", "0") == "1"

if not VK_TOKEN:
    raise RuntimeError("Добавьте VK_TOKEN в файл .env")


class ConfigurableHttpClient(AiohttpClient):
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


bot = Bot(api=API(VK_TOKEN, http_client=ConfigurableHttpClient()))


@bot.on.message(text=["Начать", "Старт", "Главное меню", "/start"])
async def show_main_menu(message: Message):
    await message.answer(
        "Здравствуйте! Я помогу выбрать услугу. Нажмите нужную кнопку.",
        keyboard=main_keyboard(),
    )


@bot.on.message(text="Услуги")
async def show_services(message: Message):
    await message.answer("Выберите услугу:", keyboard=services_keyboard())


@bot.on.message(text="Прайс-лист")
async def show_prices(message: Message):
    await message.answer(price_list(), keyboard=main_keyboard())


@bot.on.message(text="Связаться с менеджером")
async def contact_manager(message: Message):
    await message.answer(
        "Напишите вопрос в этом чате. Менеджер ответит в рабочее время с 9:00 до 18:00.",
        keyboard=main_keyboard(),
    )


@bot.on.message()
async def show_service_or_help(message: Message):
    service = SERVICES.get((message.text or "").strip())
    if service:
        await message.answer(
            f"{message.text}\n\n{service['description']}\nСтоимость: {service['price']}",
            keyboard=services_keyboard(),
        )
        return
    await message.answer("Пожалуйста, выберите действие с помощью кнопок.", keyboard=main_keyboard())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    print("VK-бот с каталогом услуг запущен")
    bot.run()
