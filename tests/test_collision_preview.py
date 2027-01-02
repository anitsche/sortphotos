"""Local synthetic-only regressions. No ExifTool process or real photos."""
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("sortphotos", Path(__file__).resolve().parents[1] / "src" / "sortphotos.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class CollisionPreviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.src = self.root / "source"
        self.dst = self.root / "dest"
        self.src.mkdir()
        (self.dst / "2020").mkdir(parents=True)
        self.addCleanup(self.temp.cleanup)

    def put(self, rel, data):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        return p

    def execute(self, sources, *, dry_run, remove_duplicates=True, missing_date=False, verbose=True):
        rows = [{"SourceFile": str(s), **({} if missing_date else {"EXIF:CreateDate": "2020:06:01 12:00:00"})} for s in sources]
        class FixtureExif:
            def __init__(self, **kwargs): pass
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def get_metadata(self, *args): return rows
        output = io.StringIO()
        with patch.object(MOD, "ExifTool", FixtureExif), contextlib.redirect_stdout(output):
            MOD.sortPhotos(str(self.src), str(self.dst), "%Y", None, copy_files=True, test=dry_run, remove_duplicates=remove_duplicates, verbose=verbose)
        return output.getvalue()

    def test_quiet_preview_reports_planned_operations(self):
        new = self.put("source/photo.jpg",b"new")
        output=self.execute([new],dry_run=True,verbose=False)
        self.assertIn("Preview only: 1 planned file operation(s) out of 1 metadata record(s); no files moved/copied.",output)
        self.assertFalse((self.dst/"2020/photo.jpg").exists())
        self.assertEqual(new.read_bytes(),b"new")

    def test_existing_different_file_preview_and_copy_agree(self):
        old = self.put("dest/2020/photo.jpg", b"AAA")
        new = self.put("source/photo.jpg", b"BBB")
        os.utime(old, (1500000000,1500000000))
        os.utime(new, (1500000000,1500000000))
        planned = self.execute([new],dry_run=True)
        self.assertIn("Planned destination: " + str(self.dst/"2020/photo_1.jpg"), planned)
        self.assertFalse((self.dst/"2020/photo_1.jpg").exists())
        self.execute([new],dry_run=False)
        self.assertEqual(old.read_bytes(),b"AAA")
        self.assertEqual((self.dst/"2020/photo_1.jpg").read_bytes(),b"BBB")
        self.assertEqual(new.read_bytes(),b"BBB")

    def test_existing_identical_is_skipped_without_new_file(self):
        old = self.put("dest/2020/photo.jpg", b"same")
        new = self.put("source/photo.jpg", b"same")
        planned = self.execute([new],dry_run=True)
        self.assertIn("Duplicate will be ignored",planned)
        self.assertNotIn("Planned destination:",planned)
        self.execute([new],dry_run=False)
        self.assertEqual(list((self.dst/"2020").iterdir()),[old])

    def test_planned_and_existing_collision_keep_duplicates(self):
        old = self.put("dest/2020/photo.jpg", b"same")
        first = self.put("source/one/photo.jpg", b"same")
        second = self.put("source/two/photo.jpg", b"same")
        planned = self.execute([first,second],dry_run=True,remove_duplicates=False)
        for i in (1,2):
            self.assertIn("Planned destination: " + str(self.dst/f"2020/photo_{i}.jpg"),planned)
            self.assertFalse((self.dst/f"2020/photo_{i}.jpg").exists())
        self.execute([first,second],dry_run=False,remove_duplicates=False)
        self.assertEqual({p.name for p in (self.dst/"2020").iterdir()},{"photo.jpg","photo_1.jpg","photo_2.jpg"})
        self.assertEqual(old.read_bytes(),b"same")

    def test_occupied_directory_uses_suffix_not_nested_copy(self):
        (self.dst/"2020/photo.jpg").mkdir()
        new = self.put("source/photo.jpg",b"new")
        planned = self.execute([new],dry_run=True)
        self.assertIn("Planned destination: " + str(self.dst/"2020/photo_1.jpg"),planned)
        self.execute([new],dry_run=False)
        self.assertEqual(list((self.dst/"2020/photo.jpg").iterdir()),[])
        self.assertEqual((self.dst/"2020/photo_1.jpg").read_bytes(),b"new")

    def test_missing_date_stays_in_source(self):
        new = self.put("source/nodate.jpg",b"new")
        self.assertIn("No valid dates",self.execute([new],dry_run=True,missing_date=True))
        self.assertEqual(list((self.dst/"2020").iterdir()),[])
        self.assertTrue(new.exists())

    def test_quiet_preview_explains_why_records_are_not_planned(self):
        self.put("dest/2020/photo.jpg", b"same")
        duplicate=self.put("source/photo.jpg",b"same")
        hidden=self.put("source/.hidden.jpg",b"hidden")
        new=self.put("source/new.jpg",b"new")
        output=self.execute([duplicate,hidden,new],dry_run=True,verbose=False)
        self.assertIn("Skipped in preview: no valid date=0; hidden=1; identical=1.",output)
        output=self.execute([new],dry_run=True,missing_date=True,verbose=False)
        self.assertIn("Skipped in preview: no valid date=1; hidden=0; identical=0.",output)
        self.assertTrue(duplicate.exists() and hidden.exists() and new.exists())
        self.assertEqual(list((self.dst/"2020").iterdir()),[self.dst/"2020/photo.jpg"])

if __name__ == "__main__":
    unittest.main()
