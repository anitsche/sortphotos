"""Synthetic preflight and lifecycle only; no real media or ExifTool."""
import test_collision_preview as collision
import test_exif_metadata as metadata
MOD=collision.MOD
import io
import unittest
from unittest.mock import Mock, patch
import contextlib
import subprocess

class ReviewPreflightTest(unittest.TestCase):
    setUp=collision.CollisionPreviewTests.setUp
    put=collision.CollisionPreviewTests.put
    execute=collision.CollisionPreviewTests.execute
    def test_existing_ancestor_blocks_preview_and_entire_batch(self):
        first=self.put("source/one.jpg",b"first")
        second=self.put("source/two.jpg",b"second")
        # A regular file occupies a directory path needed by the batch.
        blocked=self.dst/"2020"
        blocked.rmdir()
        blocked.write_bytes(b"occupied")
        for dry in (True,False):
            with self.subTest(dry=dry), self.assertRaisesRegex(ValueError,"Destination directory"):
                self.execute([first,second],dry_run=dry)
            self.assertEqual(blocked.read_bytes(),b"occupied")
            self.assertEqual(first.read_bytes(),b"first")
            self.assertEqual(second.read_bytes(),b"second")

    def test_late_blocked_date_does_not_copy_earlier_item(self):
        first=self.put("source/one.jpg",b"first")
        second=self.put("source/two.jpg",b"second")
        blocked=self.dst/"2021"
        blocked.write_bytes(b"occupied")
        rows=[{"SourceFile":str(first),"EXIF:CreateDate":"2020:06:01 12:00:00"},
              {"SourceFile":str(second),"EXIF:CreateDate":"2021:06:01 12:00:00"}]
        fake=Mock()
        fake.return_value.__enter__ = Mock(return_value=Mock(get_metadata=Mock(return_value=rows)))
        fake.return_value.__exit__ = Mock(return_value=False)
        with patch.object(MOD,"ExifTool",fake), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError,"Destination directory"):
                MOD.sortPhotos(str(self.src),str(self.dst),"%Y",None,copy_files=True)
        self.assertFalse((self.dst/"2020/one.jpg").exists())
        self.assertEqual(first.read_bytes(),b"first")
        self.assertEqual(second.read_bytes(),b"second")

    def _batch(self,rows,dry,copy_files=True):
        fake=Mock()
        fake.return_value.__enter__=Mock(return_value=Mock(get_metadata=Mock(return_value=rows)))
        fake.return_value.__exit__=Mock(return_value=False)
        out=io.StringIO()
        with patch.object(MOD,"ExifTool",fake), contextlib.redirect_stdout(out):
            MOD.sortPhotos(str(self.src),str(self.dst),"%Y",None,copy_files=copy_files,test=dry)
        return out.getvalue()

    def test_alias_directories_do_not_overwrite_planned_file(self):
        first=self.put("source/one/photo.jpg",b"first")
        second=self.put("source/two/photo.jpg",b"second")
        (self.dst/"2021").symlink_to(self.dst/"2020",target_is_directory=True)
        rows=[{"SourceFile":str(first),"EXIF:CreateDate":"2020:06:01 12:00:00"},
              {"SourceFile":str(second),"EXIF:CreateDate":"2021:06:01 12:00:00"}]
        planned=self._batch(rows,True)
        self.assertIn("photo_1.jpg",planned)
        self._batch(rows,False)
        self.assertEqual((self.dst/"2020/photo.jpg").read_bytes(),b"first")
        self.assertEqual((self.dst/"2020/photo_1.jpg").read_bytes(),b"second")

    def test_late_missing_source_blocks_batch(self):
        first=self.put("source/one.jpg",b"first")
        rows=[{"SourceFile":str(first),"EXIF:CreateDate":"2020:06:01 12:00:00"},
              {"SourceFile":str(self.src/"missing.jpg"),"EXIF:CreateDate":"2020:06:01 12:00:00"}]
        for dry in (True,False):
            with self.assertRaisesRegex(ValueError,"Source file"):
                self._batch(rows,dry)
            self.assertFalse((self.dst/"2020/one.jpg").exists())
            self.assertEqual(first.read_bytes(),b"first")

    def test_repeated_source_blocks_move_before_any_mutation(self):
        first=self.put("source/one.jpg",b"first")
        row={"SourceFile":str(first),"EXIF:CreateDate":"2020:06:01 12:00:00"}
        with self.assertRaisesRegex(ValueError,"Duplicate source"):
            self._batch([row,row],False,copy_files=False)
        self.assertEqual(first.read_bytes(),b"first")
        self.assertFalse((self.dst/"2020/one.jpg").exists())

class ReviewMetadataTest(unittest.TestCase):
    invoke=metadata.ExifMetadataTest.invoke
    def test_missing_and_invalid_source_file(self):
        for raw in ('[{}]','[{"SourceFile":null}]','[{"SourceFile":""}]','[{"SourceFile":"   "}]','[{"SourceFile":42}]'):
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError,"SourceFile"):
                self.invoke(raw)

class ReviewCleanupTest(unittest.TestCase):
    def test_primary_error_survives_broken_pipe_and_process_is_reaped(self):
        tool=MOD.ExifTool()
        tool.process=Mock()
        tool.process.stdin.write.side_effect=BrokenPipeError("closed")
        with self.assertRaisesRegex(IOError,"primary EOF"):
            try:
                raise IOError("primary EOF")
            finally:
                tool.__exit__(IOError, IOError("primary EOF"), None)
        tool.process.stdin.close.assert_called_once()
        tool.process.stdout.close.assert_called_once()
        tool.process.wait.assert_called_once_with(timeout=5)

    def test_normal_exit_closes_and_waits(self):
        tool=MOD.ExifTool()
        tool.process=Mock()
        tool.__exit__(None,None,None)
        tool.process.stdin.write.assert_called_once_with(b'-stay_open\nFalse\n')
        tool.process.stdin.close.assert_called_once()
        tool.process.stdout.close.assert_called_once()
        tool.process.wait.assert_called_once_with(timeout=5)

    def test_final_wait_timeout_preserves_primary_error(self):
        tool=MOD.ExifTool()
        tool.process=Mock()
        tool.process.wait.side_effect=subprocess.TimeoutExpired("synthetic",5)
        with self.assertRaisesRegex(IOError,"primary EOF"):
            try:
                raise IOError("primary EOF")
            finally:
                tool.__exit__(IOError,IOError("primary EOF"),None)
        tool.process.terminate.assert_called_once()
        tool.process.kill.assert_called_once()
        self.assertEqual(tool.process.wait.call_count,3)
