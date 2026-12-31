"""Check date grouping through the original EXIF parser; no photo files."""
from datetime import datetime
import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location("sortphotos", Path(__file__).resolve().parents[1] / "src" / "sortphotos.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class ExifOffsetTests(unittest.TestCase):
    def test_positive_fractional_offset_subtracts_whole_offset(self):
        self.assertEqual(MOD.parse_date_exif("2020:06:01 00:10:00+05:30"), datetime(2020,5,31,18,40))
    def test_positive_zero_hour_offset_crosses_midnight(self):
        self.assertEqual(MOD.parse_date_exif("2020:06:01 00:10:00+00:30"), datetime(2020,5,31,23,40))
    def test_negative_fractional_offset_adds_whole_offset(self):
        self.assertEqual(MOD.parse_date_exif("2020:05:31 23:50:00-03:30"), datetime(2020,6,1,3,20))
    def test_whole_hour_and_z_are_unchanged(self):
        self.assertEqual(MOD.parse_date_exif("2020:06:01 12:00:00+02:00"), datetime(2020,6,1,10))
        self.assertEqual(MOD.parse_date_exif("2020:06:01 12:00:00Z"), datetime(2020,6,1,12))
    def test_bad_offset_is_not_silently_normalized(self):
        self.assertIsNone(MOD.parse_date_exif("2020:06:01 12:00:00+05:75"))
    def test_no_offset_preserves_local_value(self):
        self.assertEqual(MOD.parse_date_exif("2020:06:01 12:00:00"), datetime(2020,6,1,12))

    def test_malformed_offset_is_not_treated_as_local(self):
        for value in ('2020:06:01 12:00:00+05','2020:06:01 12:00:00+05:30junk','2020:06:01 12:00:00Z+00:00'):
            self.assertIsNone(MOD.parse_date_exif(value))
        self.assertEqual(MOD.parse_date_exif("2020:06:01 12:00"),datetime(2020,6,1,12))

if __name__ == "__main__":
    unittest.main()
