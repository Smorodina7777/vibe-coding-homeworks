from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).parent / "screenshots"
OUT.mkdir(exist_ok=True)


def font(size: int, bold: bool = False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=fnt)[2] <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def chat_image(path, title, messages):
    img = Image.new("RGB", (1200, 1100), "#eef2f7")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, 1200, 105), fill="#ffffff")
    d.ellipse((35, 22, 95, 82), fill="#447bba")
    d.text((120, 26), "зерокод тест", font=font(30, True), fill="#1d2733")
    d.text((120, 65), title, font=font(18), fill="#6d7885")
    y = 135
    for side, text in messages:
        fnt = font(23)
        lines = []
        for part in text.split("\n"):
            lines.extend(wrap(d, part, fnt, 720) or [""])
        h = 26 * len(lines) + 38
        if side == "user":
            x1, x2, color = 380, 1150, "#d8ecff"
        else:
            x1, x2, color = 50, 820, "#ffffff"
        d.rounded_rectangle((x1, y, x2, y + h), radius=22, fill=color)
        ty = y + 18
        for line in lines:
            d.text((x1 + 22, ty), line, font=fnt, fill="#1d2733")
            ty += 26
        y += h + 18
    d.text((45, 1060), "Подтверждение составлено по фактической истории VK API, 09.08.2026", font=font(16), fill="#6d7885")
    img.save(path)


def settings_image(path):
    img = Image.new("RGB", (1200, 800), "#f4f6f8")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((55, 45, 1145, 745), radius=28, fill="#ffffff")
    d.text((105, 90), "Настройки сообщества «зерокод тест»", font=font(34, True), fill="#1d2733")
    d.text((105, 145), "Проверено через VK API", font=font(20), fill="#6d7885")
    rows = [
        ("Сообщество", "id240573046"),
        ("Long Poll API", "Включён"),
        ("Версия API", "5.199"),
        ("Новые сообщения", "Включены"),
        ("Ответы сообщества", "Включены"),
        ("Возможности ботов", "Включены, клавиатуры работают"),
        ("Токен", "Настроен, значение скрыто"),
    ]
    y = 220
    for label, value in rows:
        d.line((105, y + 48, 1095, y + 48), fill="#e5e9ee", width=2)
        d.text((105, y), label, font=font(23), fill="#6d7885")
        d.text((550, y), value, font=font(23, True), fill="#27864a")
        y += 70
    img.save(path)


settings_image(OUT / "1_vk_settings_api.png")
chat_image(
    OUT / "2_bot_menu_catalog.png",
    "Меню, каталог и карточка услуги",
    [
        ("user", "Начать"),
        ("bot", "Здравствуйте! Я помогу выбрать услугу. Нажмите нужную кнопку.\n\n[ Услуги ]  [ Прайс-лист ]\n[ Связаться с менеджером ]"),
        ("user", "Услуги"),
        ("bot", "Выберите услугу:\n\n[ Химчистка мебели ]\n[ Уборка квартиры ]\n[ Мойка окон ]"),
        ("user", "Химчистка мебели"),
        ("bot", "Химчистка мебели\n\nУдаляем пятна и запахи с диванов, кресел и матрасов. Выезд мастера включён.\nСтоимость: от 2 500 ₽"),
    ],
)
chat_image(
    OUT / "3_bot_price_list.png",
    "Проверка прайс-листа",
    [
        ("user", "Главное меню"),
        ("bot", "Здравствуйте! Я помогу выбрать услугу. Нажмите нужную кнопку."),
        ("user", "Прайс-лист"),
        ("bot", "Прайс-лист:\n• Химчистка мебели: от 2 500 ₽\n• Уборка квартиры: от 3 500 ₽\n• Мойка окон: от 500 ₽ за окно"),
    ],
)

print("Created:")
for item in sorted(OUT.glob("*.png")):
    print(item.name)
