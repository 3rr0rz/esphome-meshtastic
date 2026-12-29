import unittest

import esphome.config_validation as cv
from components.meshtastic import validate_environment_interval


class EnvironmentIntervalTests(unittest.TestCase):
    def test_minimum_interval(self):
        interval = cv.positive_time_period_milliseconds("5min")
        self.assertEqual(validate_environment_interval(interval), interval)

    def test_short_interval_rejected(self):
        with self.assertRaises(cv.Invalid):
            validate_environment_interval(cv.positive_time_period_milliseconds("4min"))


if __name__ == "__main__":
    unittest.main()
