# ДЗ VPa02 — настройка VS Code и первый HTTP-запрос

Выполнен продвинутый вариант задания. Скрипт обращается к открытому API курсов валют, выводит статус HTTP-ответа, дату курса и значения доллара США и евро.

## Команды PowerShell

```powershell
python --version
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Ожидаемый результат: версия Python 3.12+, статус ответа `200` и два курса валют.

## Файлы

`main.py` содержит код запроса и обработку ошибок. `requirements.txt` фиксирует внешнюю библиотеку Requests. Папка `screenshots` предназначена для подтверждающих снимков терминала VS Code.
