# Бот для бюджета поездок

Создай виртуальное окружение, установи `pip install -r requirements.txt`, скопируй .env.example в .env и впиши BOT_TOKEN. Запуск: `python main.py`.

- /start показывает подсказку и текущую поездку.
- /newtrip Берлин EUR 300 сохраняет поездку и ее бюджет.
- /balance показывает сохраненный бюджет.
- /convert 25 EUR USD конвертирует сумму.

Поездки хранятся в локальной SQLite-базе по ID пользователя. Конвертация справочная и не меняет бюджет.

[Rates By Exchange Rate API](https://www.exchangerate-api.com)
