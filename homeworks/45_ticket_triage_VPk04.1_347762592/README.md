# MVP обработки обращений

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
# Перед запуском настрой PROXY_API_KEY в окружении, не добавляй его в Git.
.venv\Scripts\python.exe -m flask --app app run --port 5003
```

В другом терминале PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:5003/triage -Method Post -ContentType 'application/json' -Body '{"text":"My invoice seems incorrect.","channel":"form","client_id":"demo-1"}'
.venv\Scripts\python.exe -m sqlite3 tickets.sqlite3 'SELECT id, channel, result, error FROM tickets;'
```

Сервис сохраняет вход и результат в SQLite. Ответ содержит категорию, черновик, уверенность и флаг передачи оператору. Черновик никуда не отправляется. При сбое модели выдаётся сообщение «Обращение передано оператору» и `escalate=true`, причина записывается в `tickets.error`. При превышении пяти запросов за минуту на один `client_id` возвращается HTTP 429 до вызова модели. `client_id` - метка демо, а не механизм аутентификации; не публикуй этот MVP как открытое API.

Тесты без сети: `.venv\Scripts\python.exe -m unittest -v`. Для живой проверки вводи только вымышленные обращения: текст и канал передаются в ProxyAPI, идентификатор клиента остаётся в SQLite.
