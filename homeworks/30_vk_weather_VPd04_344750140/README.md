# Погодный VK-бот - VPd04

Продвинутый вариант: вместо OpenWeather используется публичный Open-Meteo для учебных запросов. Отдельный ключ погоды не нужен.

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Добавь токен сообщества в `.env`. Включи сообщения, возможности ботов и Bots Long Poll API с событием «Входящее сообщение». Запуск: `.venv\Scripts\python.exe bot.py`.

Кнопки: «Погода», «Прогноз» и «Сравнить». Бот подскажет формат команды. Примеры: `Погода Берлин`, `Прогноз Париж`, `Сравнить Берлин; Париж`.

Проверка только погодного модуля, без VK: `python commands.py Сравнить "Берлин; Париж"`.

Данные: [Open-Meteo Forecast API](https://open-meteo.com/en/docs) и [Open-Meteo Geocoding](https://open-meteo.com/en/docs/geocoding-api).
