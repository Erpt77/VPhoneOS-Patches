#!/usr/bin/env python3
import io
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

from inspect_android_rom import ANDROID_SPARSE_MAGIC, inspect_archive, inspect_sparse_header, safe_member_name


class RomInspectorTests(unittest.TestCase):
    def test_member_path_validation(self):
        self.assertTrue(safe_member_name("payload/system.img"))
        self.assertFalse(safe_member_name("../outside.img"))
        self.assertFalse(safe_member_name("/absolute/system.img"))
        self.assertFalse(safe_member_name(r"..\\outside.img"))
        self.assertFalse(safe_member_name(r"C:\\outside.img"))

    def test_sparse_header(self):
        header = struct.pack("<IHHHHIIII", ANDROID_SPARSE_MAGIC, 1, 0, 28, 12, 4096, 3, 2, 0)
        parsed = inspect_sparse_header(io.BytesIO(header))
        self.assertIsNotNone(parsed)
        self.assertTrue(parsed["valid_header"])
        self.assertEqual(parsed["expanded_size_bytes"], 12288)
        self.assertEqual(parsed["chunk_count"], 2)

    def test_archive_is_inspected_without_extraction(self):
        sparse = struct.pack("<IHHHHIIII", ANDROID_SPARSE_MAGIC, 1, 0, 28, 12, 4096, 2, 1, 0)
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "candidate.zip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("system.img", sparse)
                zf.writestr("../escape.txt", "not extracted")
            report = inspect_archive(archive)
            self.assertEqual(report["unsafe_entry_names"], ["../escape.txt"])
            self.assertEqual(report["partition_images"][0]["format"], "android_sparse")
            self.assertTrue(report["assessment"].startswith("REJECT"))


if __name__ == "__main__":
    unittest.main()
