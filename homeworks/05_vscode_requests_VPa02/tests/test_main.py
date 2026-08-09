import unittest
from unittest.mock import Mock, patch

import main


class CurrencyApiTests(unittest.TestCase):
    @patch("main.requests.get")
    def test_get_currency_rates(self, mock_get):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {"Valute": {"USD": {"Value": 80}}}
        mock_get.return_value = response

        result = main.get_currency_rates()

        self.assertEqual(result["Valute"]["USD"]["Value"], 80)
        mock_get.assert_called_once_with(main.API_URL, timeout=15)
        response.raise_for_status.assert_called_once()


if __name__ == "__main__":
    unittest.main()
