from vkbottle import Keyboard, KeyboardButtonColor, Text


def main_keyboard() -> str:
    return (
        Keyboard(one_time=False, inline=False)
        .add(Text("Услуги"), color=KeyboardButtonColor.PRIMARY)
        .add(Text("Прайс-лист"), color=KeyboardButtonColor.POSITIVE)
        .row()
        .add(Text("Связаться с менеджером"), color=KeyboardButtonColor.SECONDARY)
        .get_json()
    )


def services_keyboard() -> str:
    keyboard = Keyboard(one_time=False, inline=False)
    for index, name in enumerate(("Химчистка мебели", "Уборка квартиры", "Мойка окон")):
        if index:
            keyboard.row()
        keyboard.add(Text(name), color=KeyboardButtonColor.PRIMARY)
    keyboard.row().add(Text("Главное меню"), color=KeyboardButtonColor.SECONDARY)
    return keyboard.get_json()
