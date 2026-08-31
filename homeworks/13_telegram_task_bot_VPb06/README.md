# Telegram-бот задач

Добавьте токен от BotFather в `.env`:

```env
BOT_TOKEN=ваш_токен
```

Установите зависимости и запустите:

```powershell
pip install -r requirements.txt
python main.py
```

Команды: `/start`, `/add`, `/list`, `/list_csv`.

## Результаты проверки

31 августа 2026 года бот проверен в Telegram: он отвечает на `/start`,
сохраняет задачу через `/add`, показывает список по `/list` и присылает CSV
по `/list_csv`.

Скриншоты для сдачи находятся в папке `screenshots`:

- `01_add_task.png` - добавление задачи;
- `02_list_tasks.png` - просмотр списка;
- `03_csv_export.png` - выгрузка CSV.
