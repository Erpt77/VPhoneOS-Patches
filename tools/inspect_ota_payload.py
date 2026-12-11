#!/usr/bin/env python3
"""Read-only parser for Android update_engine payload.bin manifests.

This tool reports partition names, target sizes, and operation types. It does
not reconstruct partition images, apply OTA operations, extract archives, or
install/flash anything. The manifest schema follows AOSP update_metadata.proto.
"""
from __future__ import annotations

import argparse
import collections
import json
import struct
import sys
from pathlib import Path

MAGIC = b"CrAU"
HEADER_SIZE = 24
MAX_MANIFEST_SIZE = 64 * 1024 * 1024
MAX_PROTO_FIELDS = 2_000_000
OP_NAMES = {
    0: "REPLACE", 1: "REPLACE_BZ", 2: "MOVE", 3: "BSDIFF",
    4: "SOURCE_COPY", 5: "SOURCE_BSDIFF", 6: "ZERO", 7: "DISCARD",
    8: "REPLACE_XZ", 9: "PUFFDIFF", 10: "SOURCE_BROTLI",
    11: "REPLACE_ZSTD",
}


class PayloadError(ValueError):
    """Malformed or unsupported payload metadata."""


def read_varint(data: bytes, offset: int) -> tuple[int, int]:
    value = 0
    for shift in range(0, 70, 7):
        if offset >= len(data):
            raise PayloadError("truncated protobuf varint")
        byte = data[offset]
        offset += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            if shift == 63 and byte > 1:
                raise PayloadError("protobuf varint exceeds 64 bits")
            return value, offset
    raise PayloadError("protobuf varint is too long")


def protobuf_fields(data: bytes):
    """Yield field number, wire type, and scalar/bytes value with bounds checks."""
    offset = 0
    count = 0
    while offset < len(data):
        count += 1
        if count > MAX_PROTO_FIELDS:
            raise PayloadError("protobuf field count exceeds safety limit")
        tag, offset = read_varint(data, offset)
        number, wire = tag >> 3, tag & 7
        if number == 0:
            raise PayloadError("protobuf field number zero")
        if wire == 0:
            value, offset = read_varint(data, offset)
        elif wire == 1:
            end = offset + 8
            if end > len(data):
                raise PayloadError("truncated 64-bit protobuf field")
            value, offset = data[offset:end], end
        elif wire == 2:
            length, offset = read_varint(data, offset)
            end = offset + length
            if end > len(data):
                raise PayloadError("length-delimited protobuf field exceeds manifest")
            value, offset = data[offset:end], end
        elif wire == 5:
            end = offset + 4
            if end > len(data):
                raise PayloadError("truncated 32-bit protobuf field")
            value, offset = data[offset:end], end
        else:
            raise PayloadError(f"unsupported protobuf wire type {wire}")
        yield number, wire, value


def _last_varint(fields, number: int):
    values = [value for field, wire, value in fields if field == number and wire == 0]
    return values[-1] if values else None


def _last_bytes(fields, number: int):
    values = [value for field, wire, value in fields if field == number and wire == 2]
    return values[-1] if values else None


def parse_operation(raw: bytes) -> int | None:
    return _last_varint(list(protobuf_fields(raw)), 1)


def parse_partition(raw: bytes) -> dict:
    fields = list(protobuf_fields(raw))
    name_raw = _last_bytes(fields, 1)
    if name_raw is None:
        return {"name": None, "warning": "partition entry has no name"}
    try:
        name = name_raw.decode("utf-8")
    except UnicodeDecodeError:
        name = name_raw.decode("utf-8", "replace")

    # Legacy metadata stores new_partition_size directly in field 4.
    target_size = _last_varint(fields, 4)
    # Newer metadata stores PartitionInfo in field 7; its size is field 1.
    info_raw = _last_bytes(fields, 7)
    if info_raw is not None:
        target_size = _last_varint(list(protobuf_fields(info_raw)), 1)

    operation_values = []
    for field, wire, value in fields:
        # Legacy InstallOperation is field 5; newer payload metadata uses 8.
        if wire == 2 and field in (5, 8):
            operation_values.append(parse_operation(value))
    counts = collections.Counter(
        OP_NAMES.get(value, f"UNKNOWN_{value}") if value is not None else "UNKNOWN"
        for value in operation_values
    )
    return {
        "name": name,
        "target_size_bytes": target_size,
        "operation_count": len(operation_values),
        "operation_types": dict(sorted(counts.items())),
    }


def inspect_payload(path: Path) -> dict:
    file_size = path.stat().st_size
    with path.open("rb") as stream:
        header = stream.read(HEADER_SIZE)
        if len(header) != HEADER_SIZE:
            raise PayloadError("file is shorter than the 24-byte payload header")
        magic, version, manifest_size, metadata_signature_size = struct.unpack(">4sQQI", header)
        if magic != MAGIC:
            raise PayloadError("missing CrAU Android OTA payload magic")
        if version not in (1, 2):
            raise PayloadError(f"unsupported payload format version {version}")
        if manifest_size == 0 or manifest_size > MAX_MANIFEST_SIZE:
            raise PayloadError("manifest size is zero or exceeds the 64 MiB safety limit")
        manifest_end = HEADER_SIZE + manifest_size
        signature_end = manifest_end + metadata_signature_size
        if signature_end > file_size:
            raise PayloadError("header declares metadata beyond end of file")
        manifest = stream.read(manifest_size)
        if len(manifest) != manifest_size:
            raise PayloadError("truncated payload manifest")

    manifest_fields = list(protobuf_fields(manifest))
    # AOSP's legacy field is 2. Some payload-v2 schema revisions use field 13.
    partition_blobs = [
        value for number, wire, value in manifest_fields
        if wire == 2 and number in (2, 13)
    ]
    partitions = [parse_partition(raw) for raw in partition_blobs]
    partitions = [item for item in partitions if item.get("name")]
    names = [item["name"] for item in partitions]
    duplicates = sorted({name for name in names if names.count(name) > 1})

    return {
        "file": str(path),
        "file_size_bytes": file_size,
        "payload_version": version,
        "manifest_size_bytes": manifest_size,
        "metadata_signature_size_bytes": metadata_signature_size,
        "manifest_partition_entries": len(partition_blobs),
        "partitions": partitions,
        "duplicate_partition_names": duplicates,
        "assessment": (
            "MANIFEST_PARSED_IMAGE_COMPATIBILITY_UNKNOWN"
            if partitions else "MANIFEST_PARSED_NO_PARTITION_ENTRIES_RECOGNIZED"
        ),
        "limitations": [
            "This parses metadata only; it does not reconstruct partition images.",
            "Delta operations may require a matching source image and cannot be treated as full images.",
            "Device-specific kernel, vendor, firmware, AVB, partition and virtual-hardware compatibility are not validated.",
            "A parsed Android OTA payload is not evidence of VPhoneOS guest compatibility.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path, help="standalone Android payload.bin")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    args = parser.parse_args()
    if not args.payload.is_file():
        parser.error(f"not a file: {args.payload}")
    try:
        report = inspect_payload(args.payload)
    except (OSError, PayloadError, struct.error) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Payload format: {report['payload_version']}")
        print(f"Partitions: {len(report['partitions'])}")
        for item in report["partitions"]:
            size = item.get("target_size_bytes")
            print(f"- {item['name']}: {size if size is not None else 'unknown'} bytes")
        print(report["assessment"])
        for note in report["limitations"]:
            print(f"NOTE: {note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
