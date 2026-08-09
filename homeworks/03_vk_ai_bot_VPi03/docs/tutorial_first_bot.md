# Первый бот на vkbottle

## Введение
Для взаимодействия с VK API используется асинхронный класс `vkbottle.API`. Эта библиотека полностью типизирована, что помогает с автодополнением в IDE.

## Типизация
Использование типизации ускоряет разработку и снижает необходимость частых обращений к документации API ВКонтакте.

## Пример первого запроса
```python
import asyncio
from vkbottle import API

async def main():
    api = API("token")
    await api.wall.post(message="#vkbottle прекрасен!")

asyncio.run(main())
```

Этот код создает пост на стене пользователя или группы.

## Создание бота
Импортируем класс `Bot` из `vkbottle.bot`. Бот предназначен для работы с группами.

```python
from vkbottle.bot import Bot

# Инициализация токеном
bot = Bot(token="token")

# Или инициализация с API
# bot = Bot(api=api)
```

## Добавление хендлеров
Добавляем обработчики событий с помощью декораторов:
- `.message` - обрабатывает любые сообщения
- `.private_message` - только личные сообщения
- `.chat_message` - только сообщения из бесед

Пример:
```python
from vkbottle.bot import Bot, Message

bot = Bot(token="token")

@bot.on.message(text="Привет")
async def hi_handler(message: Message):
    users_info = await bot.api.users.get(message.from_id)
    await message.answer(f"Привет, {users_info[0].first_name}")

bot.run_forever()
```

`bot.run_forever()` запускает бота.

## Важное
Проверьте в настройках группы включение LongPoll и нужных событий (например, новых сообщений).

---

[Исходник](https://vkbottle.readthedocs.io/ru/latest/tutorial/first-bot/)