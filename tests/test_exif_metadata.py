"""Metadata decoding must report failure rather than exiting successfully."""
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("sortphotos", Path(__file__).resolve().parents[1] / "src" / "sortphotos.py")
MOD=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class ExifMetadataTest(unittest.TestCase):
    def invoke(self, output):
        tool=MOD.ExifTool()
        with patch.object(tool,"execute",return_value=output):
            return tool.get_metadata("-json")

    def test_bad_json_is_explicit_failure(self):
        with self.assertRaisesRegex(ValueError,"invalid JSON"):
            self.invoke("{broken")
    def test_wrong_shape_is_explicit_failure(self):
        with self.assertRaisesRegex(ValueError,"expected a list"):
            self.invoke('{"SourceFile":"demo.jpg"}')
    def test_valid_empty_and_valid_record(self):
        self.assertEqual(self.invoke("[]"),[])
        self.assertEqual(self.invoke('[{"SourceFile":"demo.jpg"}]'),[{"SourceFile":"demo.jpg"}])

    def test_empty_metadata_date_list_does_not_skip_other_valid_date(self):
        result=MOD.get_oldest_timestamp({'SourceFile':'demo.jpg','EXIF:CreateDate':[],'EXIF:DateTimeOriginal':'2020:06:01 12:00:00'},[],[])
        self.assertEqual(result[1].year,2020)
