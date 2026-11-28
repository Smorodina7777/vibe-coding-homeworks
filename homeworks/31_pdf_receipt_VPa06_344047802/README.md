# PDF-чек из CSV - VPa06

```powershell
python -m pip install -r requirements.txt
python make_receipt.py
```

Скрипт берёт 5 строк из `items.csv`, заполняет HTML-шаблон, считает суммы и сохраняет `output/receipt.pdf`. В конце открывает файл в программе по умолчанию. Чтобы запустить без открытия: `python make_receipt.py --no-open`. Можно передать путь к своему CSV первым аргументом.

Промпт: «Напиши CLI на Python. Возьми CSV с колонками product, price и qty, проверь данные и заполни HTML-шаблон через Jinja2. Посчитай стоимость каждой позиции и общий итог без ошибок округления. Сделай PDF из HTML, сохрани его в output и открой. Добавь тестовый CSV из пяти строк и короткую инструкцию».
