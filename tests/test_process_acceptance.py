"""Actual child process and filesystem acceptance on generated stub data only.

The tiny Perl fixture implements the already-used stay-open framing. It is not
ExifTool, does not parse media, and uses no real photo data.
"""
import contextlib
import functools
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

SPEC=importlib.util.spec_from_file_location("sortphotos",Path(__file__).resolve().parents[1]/"src"/"sortphotos.py")
MOD=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(MOD)

PERL_FIXTURE=r"""
use strict;
use warnings;
use FindBin;
$| = 1;
while (my $line = <STDIN>) {
    chomp $line;
    if ($line eq 'False') { exit 0; }
    if ($line eq '-execute') {
        open(my $fh, '<:raw', "$FindBin::Bin/metadata.json") or die "missing synthetic fixture";
        local $/;
        my $data = <$fh>;
        close($fh);
        print $data;
        print "\n{ready}\n";
    }
}
"""

@unittest.skipUnless(shutil.which("perl"),"Perl runtime unavailable")
class ProcessAcceptance(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.script=self.root/"synthetic-exif.pl"
        self.script.write_text(PERL_FIXTURE,encoding="utf-8")
        self.fixture=self.root/"metadata.json"
    def test_real_child_framing_reuse_and_shutdown(self):
        expected=[{"SourceFile":"fictional-é.jpg","EXIF:CreateDate":"2020:06:01 12:00:00"}]
        self.fixture.write_text(json.dumps(expected,ensure_ascii=False),encoding="utf-8")
        with MOD.ExifTool(executable=str(self.script)) as tool:
            self.assertEqual(tool.get_metadata("-json"),expected)
            self.assertEqual(tool.get_metadata("-json"),expected)
        self.assertEqual(tool.process.poll(),0)
        self.assertTrue(tool.process.stdin.closed and tool.process.stdout.closed)
    def test_real_child_eof_retains_primary_error(self):
        self.script.write_text("use strict; while (<STDIN>) { exit 7 if /-execute/; }\n")
        tool=MOD.ExifTool(executable=str(self.script))
        with self.assertRaisesRegex(IOError,"closed before the ready marker"):
            with tool:
                tool.get_metadata("-json")
        self.assertEqual(tool.process.poll(),7)
        self.assertTrue(tool.process.stdin.closed and tool.process.stdout.closed)
    def test_actual_sort_entry_point_preview_and_copy_model_agree(self):
        source=self.root/"source";source.mkdir()
        dest=self.root/"dest"
        file=source/"dummy.jpg";file.write_bytes(b"synthetic, not media")
        self.fixture.write_text(json.dumps([{"SourceFile":str(file),"EXIF:CreateDate":"2020:06:01 12:00:00"}]))
        factory=functools.partial(MOD.ExifTool,executable=str(self.script))
        with patch.object(MOD,"ExifTool",factory):
            out=io.StringIO()
            with contextlib.redirect_stdout(out):
                MOD.sortPhotos(str(source),str(dest),"%Y",None,copy_files=True,test=True)
            self.assertIn(str(dest/"2020"/"dummy.jpg"),out.getvalue())
            self.assertFalse(dest.exists())
            with contextlib.redirect_stdout(io.StringIO()):
                MOD.sortPhotos(str(source),str(dest),"%Y",None,copy_files=True,test=False)
        self.assertEqual((dest/"2020"/"dummy.jpg").read_bytes(),file.read_bytes())
        self.assertEqual(file.read_bytes(),b"synthetic, not media")

if __name__=="__main__":unittest.main()
