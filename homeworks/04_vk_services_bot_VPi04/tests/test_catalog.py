import json
import unittest

from keyboards import main_keyboard, services_keyboard
from services import SERVICES, price_list


class CatalogTests(unittest.TestCase):
    def test_catalog_contains_three_services(self):
        self.assertEqual(len(SERVICES), 3)

    def test_every_service_has_price_and_description(self):
        for service in SERVICES.values():
            self.assertTrue(service["price"])
            self.assertTrue(service["description"])

    def test_price_list_contains_all_services(self):
        text = price_list()
        for name in SERVICES:
            self.assertIn(name, text)

    def test_main_keyboard_contains_required_buttons(self):
        labels = [
            button["action"]["label"]
            for row in json.loads(main_keyboard())["buttons"]
            for button in row
        ]
        self.assertEqual(labels, ["Услуги", "Прайс-лист", "Связаться с менеджером"])

    def test_services_keyboard_contains_back_button(self):
        labels = [
            button["action"]["label"]
            for row in json.loads(services_keyboard())["buttons"]
            for button in row
        ]
        self.assertIn("Главное меню", labels)


if __name__ == "__main__":
    unittest.main()
