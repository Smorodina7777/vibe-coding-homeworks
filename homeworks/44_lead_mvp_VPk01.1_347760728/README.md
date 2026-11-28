# MVP приёма заявок

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m flask --app app run --port 5002
```

В другом терминале PowerShell:

```powershell
Invoke-RestMethod http://127.0.0.1:5002/lead -Method Post -ContentType 'application/json' -Body '{"name":"Demo","contact":"demo@example.test","source":"form","comment":"Test"}'
.venv\Scripts\python.exe -m sqlite3 leads.sqlite3 'SELECT id, source, created_at FROM leads;'
```

Успех: HTTP 201 и идентификатор заявки, в логе Flask появится `lead_received id=...`. Невалидный JSON и пустой контакт дают HTTP 400, недоступная БД - HTTP 500 и `lead_storage_failed`. Контакт и комментарий в лог не попадают. Для демонстрации используй только вымышленные данные.

Тесты: `.venv\Scripts\python.exe -m unittest -v`.
