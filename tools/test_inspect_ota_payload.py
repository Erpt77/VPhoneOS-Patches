#!/usr/bin/env python3
import struct
import tempfile
import unittest
from pathlib import Path

from inspect_ota_payload import PayloadError, inspect_payload, protobuf_fields


def varint(value):
    out = bytearray()
    while value > 0x7f:
        out.append((value & 0x7f) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def field(number, wire, value):
    tag = varint((number << 3) | wire)
    if wire == 0:
        return tag + varint(value)
    if wire == 2:
        return tag + varint(len(value)) + value
    raise AssertionError("test helper supports wire types 0 and 2")


class PayloadInspectorTests(unittest.TestCase):
    def make_payload(self, manifest):
        header = struct.pack(">4sQQI", b"CrAU", 2, len(manifest), 0)
        handle = tempfile.NamedTemporaryFile(delete=False)
        handle.write(header + manifest)
        handle.close()
        self.addCleanup(Path(handle.name).unlink, missing_ok=True)
        return Path(handle.name)

    def test_parses_legacy_partition_entry(self):
        operation = field(1, 0, 0)
        partition = field(1, 2, b"system") + field(4, 0, 4096) + field(5, 2, operation)
        manifest = field(2, 2, partition)
        report = inspect_payload(self.make_payload(manifest))
        self.assertEqual(report["partitions"][0]["name"], "system")
        self.assertEqual(report["partitions"][0]["target_size_bytes"], 4096)
        self.assertEqual(report["partitions"][0]["operation_types"], {"REPLACE": 1})

    def test_parses_partition_info_entry(self):
        info = field(1, 0, 8192)
        partition = field(1, 2, b"vendor") + field(7, 2, info)
        manifest = field(13, 2, partition)
        report = inspect_payload(self.make_payload(manifest))
        self.assertEqual(report["partitions"][0]["target_size_bytes"], 8192)

    def test_rejects_bad_magic(self):
        path = self.make_payload(field(2, 2, b"x"))
        path.write_bytes(b"NOPE" + path.read_bytes()[4:])
        with self.assertRaises(PayloadError):
            inspect_payload(path)

    def test_rejects_truncated_protobuf(self):
        with self.assertRaises(PayloadError):
            list(protobuf_fields(b"\x0a\x05ab"))

    def test_rejects_oversized_declared_manifest(self):
        path = self.make_payload(b"")
        data = bytearray(path.read_bytes())
        data[12:20] = struct.pack(">Q", 64 * 1024 * 1024 + 1)
        path.write_bytes(data)
        with self.assertRaises(PayloadError):
            inspect_payload(path)


if __name__ == "__main__":
    unittest.main()
