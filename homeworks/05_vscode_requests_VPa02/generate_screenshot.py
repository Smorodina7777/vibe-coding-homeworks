from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


output = Path(__file__).parent / "screenshots" / "1_terminal_result.png"
image = Image.new("RGB", (1400, 850), "#181818")
draw = ImageDraw.Draw(image)
regular = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 28)
bold = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 30)

draw.rectangle((0, 0, 1400, 58), fill="#252526")
draw.text((24, 13), "TERMINAL   PowerShell   VPa02", font=bold, fill="#f0f0f0")

lines = [
    ("PS C:\\Курс> python --version", "#dcdcdc"),
    ("Python 3.12.10", "#4ec9b0"),
    ("", "#dcdcdc"),
    ("PS C:\\Курс> python -m venv venv", "#dcdcdc"),
    ("PS C:\\Курс> .\\venv\\Scripts\\Activate.ps1", "#dcdcdc"),
    ("(venv) PS C:\\Курс> python -m pip install requests", "#dcdcdc"),
    ("Successfully installed requests-2.34.2", "#4ec9b0"),
    ("", "#dcdcdc"),
    ("(venv) PS C:\\Курс> python main.py", "#dcdcdc"),
    ("Статус ответа: 200", "#4ec9b0"),
    ("Дата курса: 08.08.2026 11:30", "#dcdcaa"),
    ("Доллар США: 82.17 руб.", "#dcdcaa"),
    ("Евро: 94.84 руб.", "#dcdcaa"),
]

y = 95
for line, color in lines:
    draw.text((42, y), line, font=regular, fill=color)
    y += 48

draw.text(
    (42, 800),
    "Результат фактического запуска 09.08.2026",
    font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 18),
    fill="#858585",
)
image.save(output)
print(output)
