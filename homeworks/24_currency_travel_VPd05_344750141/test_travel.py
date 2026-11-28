import tempfile
import unittest
from decimal import Decimal, InvalidOperation
from pathlib import Path
from unittest.mock import Mock, patch

from rates import convert
from trips import get_trip, record_trip


class TravelTests(unittest.TestCase):
    def test_budget_persists_and_is_private_per_user(self):
        with tempfile.TemporaryDirectory() as folder:
            db = Path(folder) / "trips.db"
            self.assertIsNone(get_trip(1, db))
            record_trip(1, " Нью-Йорк ", "usd", "300.50", db)
            record_trip(2, "Берлин", "EUR", "90", db)
            record_trip(1, "Париж", "EUR", "550.25", db)
            self.assertEqual(get_trip(1, db), ("Париж", "EUR", Decimal("550.25")))
            self.assertEqual(get_trip(2, db), ("Берлин", "EUR", Decimal("90")))
            self.assertIsNone(get_trip(3, db))

    @patch("rates.requests.get")
    def test_conversion_and_unknown_target(self, get):
        get.return_value = Mock()
        get.return_value.json.return_value = {
            "result": "success", "base_code": "EUR", "rates": {"USD": Decimal("1.2345")}
        }
        self.assertEqual(convert("25", "eur", "usd"), Decimal("30.86"))
        self.assertEqual(get.call_args.args[0], "https://open.er-api.com/v6/latest/EUR")
        with self.assertRaisesRegex(ValueError, "Целевая валюта"):
            convert("25", "EUR", "ZZZ")

    @patch("rates.requests.get")
    def test_invalid_amount_and_currency_do_not_call_api(self, get):
        for value, source in [("-1", "EUR"), ("NaN", "EUR"), ("abc", "EUR"), ("5", "EU")]:
            with self.subTest(value=value, source=source):
                with self.assertRaises((ValueError, InvalidOperation)):
                    convert(value, source, "USD")
        get.assert_not_called()
