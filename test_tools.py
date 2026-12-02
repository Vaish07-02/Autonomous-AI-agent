import os
import unittest

from tools import calculator, weather


class TestCalculator(unittest.TestCase):
    def test_add(self):
        self.assertEqual(calculator([2, 3, 4], "add"), 9)

    def test_empty_list_is_rejected(self):
        with self.assertRaises(ValueError):
            calculator([], "add")
    def test_multiply(self):
        self.assertEqual(calculator([2, 3, 4], "multiply"), 24)

    def test_unknown_operation_is_rejected(self):
        with self.assertRaises(ValueError):
            calculator([1, 2], "divide")


class TestWeatherFailure(unittest.TestCase):
    def test_simulated_timeout(self):
        os.environ["SIMULATE_WEATHER_TIMEOUT"] = "1"
        try:
            with self.assertRaises(TimeoutError):
                weather("Mysuru")
        finally:
            del os.environ["SIMULATE_WEATHER_TIMEOUT"]


if __name__ == "__main__":
    unittest.main()