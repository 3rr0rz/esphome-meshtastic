import unittest

from esphome.config_validation import Invalid
from components.meshtastic.coordinates import parse_latitude, parse_longitude


class CoordinateTests(unittest.TestCase):
    def test_decimal(self):
        self.assertEqual(parse_latitude(50.5), 50.5)
        self.assertEqual(parse_longitude("-12.25"), -12.25)

    def test_degrees_minutes_seconds(self):
        self.assertAlmostEqual(parse_latitude("50° 30' 18\" N"), 50.505)
        self.assertAlmostEqual(parse_longitude("12° 30′ W"), -12.5)
        self.assertAlmostEqual(parse_latitude("-10° 30′ S"), -10.5)

    def test_invalid_values(self):
        for value in ("garbage", "", "50° 60'", "50° 20\" N", "-50 N", "12 E"):
            with self.subTest(value=value), self.assertRaises(Invalid):
                parse_latitude(value)
        for value in ("12 N", "12° 20′ 60″ E", float("nan")):
            with self.subTest(value=value), self.assertRaises(Invalid):
                parse_longitude(value)


if __name__ == "__main__":
    unittest.main()
