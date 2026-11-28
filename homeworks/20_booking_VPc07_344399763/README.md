# VPc07. Бронирование столиков

Создайте отдельную пустую базу PostgreSQL booking. Скопируйте .env.example в .env и заполните параметры подключения. Команды ниже рассчитаны на пустую базу.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py init
python app.py user Анна
python app.py user Иван
python app.py user Мария
python app.py table 1 2
python app.py table 2 4
python app.py table 3 6
python app.py book 1 1 2027-01-10T18:00 2027-01-10T19:00
python app.py book 2 2 2027-01-10T18:30 2027-01-10T20:00
python app.py list
python app.py check 3 1 2027-01-10T18:30 2027-01-10T19:30
```

Последняя команда покажет, что стол занят. Интервалы считаются полуоткрытыми, поэтому следующая бронь может начинаться ровно в момент окончания предыдущей. При создании брони проверка и запись проходят в одной транзакции с блокировкой строки стола.
