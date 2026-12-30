"""ExifTool pipe handling with synthetic chunks, no ExifTool process or photos."""
import contextlib
import importlib.util
import io
from pathlib import Path
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("sortphotos", Path(__file__).resolve().parents[1] / "src" / "sortphotos.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)

class Stdout:
    def fileno(self):
        return 42

class Process:
    def __init__(self):
        self.stdin = io.BytesIO()
        self.stdout = Stdout()

class ExifStreamTest(unittest.TestCase):
    def execute(self, chunks, verbose=False):
        tool = MOD.ExifTool(verbose=verbose)
        tool.process = Process()
        output = io.StringIO()
        with patch.object(MOD.os, "read", side_effect=chunks), contextlib.redirect_stdout(output):
            value = tool.execute("-json")
        self.assertIn(b"-execute\n",tool.process.stdin.getvalue())
        return value,output.getvalue()

    def test_fragmented_unicode_and_sentinel(self):
        value,printed = self.execute([b'{"name":"caf\xc3', b'\xa9"}\n{rea', b'dy}\n'], verbose=True)
        self.assertEqual(value,'{"name":"café"}\n')
        self.assertIn("café",printed)

    def test_eof_does_not_read_forever(self):
        with self.assertRaisesRegex(IOError,"closed before"):
            self.execute([b'{"name":', b'', RuntimeError("unexpected extra read")])

    def test_ascii_success(self):
        self.assertEqual(self.execute([b'[]\n{ready}\n'])[0],"[]\n")

if __name__ == "__main__":
    unittest.main()
