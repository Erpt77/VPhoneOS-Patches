#!/usr/bin/env python3
"""Read-only Android ROM archive preflight inspector.

This tool never extracts, flashes, installs, or modifies an image. It reports
archive structure and a few standard Android image signatures so that an
engine-specific importer can be designed only after the target contract is
known.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
import zipfile
from pathlib import Path, PurePosixPath

ANDROID_SPARSE_MAGIC = 0xED26FF3A
ANDROID_BOOT_MAGIC = b"ANDROID!"
PARTITION_NAMES = {
    "boot.img", "init_boot.img", "vendor_boot.img", "dtbo.img", "vbmeta.img",
    "super.img", "system.img", "system_ext.img", "product.img", "vendor.img",
    "odm.img", "recovery.img", "userdata.img",
}
MAX_ENTRIES = 100_000
MAX_METADATA_BYTES = 2 * 1024 * 1024


def safe_member_name(name: str) -> bool:
    """Reject absolute paths, traversal components, and Windows drive paths."""
    if not name or "\x00" in name or name.startswith(("/", "\\")):
        return False
    normalized = name.replace("\\", "/")
    path = PurePosixPath(normalized)
    if path.is_absolute() or any(part in ("..", "") for part in path.parts):
        return False
    return not (len(normalized) >= 2 and normalized[1] == ":")


def inspect_sparse_header(stream) -> dict | None:
    stream.seek(0)
    header = stream.read(28)
    if len(header) < 28:
        return None
    magic, major, minor, file_hdr_sz, chunk_hdr_sz, block_size, total_blocks, total_chunks, checksum = struct.unpack(
        "<IHHHHIIII", header
    )
    if magic != ANDROID_SPARSE_MAGIC:
        return None
    if major != 1 or file_hdr_sz < 28 or chunk_hdr_sz < 12 or block_size == 0:
        return {"format": "android_sparse", "valid_header": False}
    return {
        "format": "android_sparse",
        "valid_header": True,
        "version": f"{major}.{minor}",
        "block_size": block_size,
        "expanded_size_bytes": block_size * total_blocks,
        "chunk_count": total_chunks,
        "checksum": f"0x{checksum:08x}",
    }


def inspect_image(zf: zipfile.ZipFile, info: zipfile.ZipInfo) -> dict:
    result = {"name": info.filename, "compressed_bytes": info.compress_size,
              "uncompressed_bytes": info.file_size}
    with zf.open(info) as stream:
        prefix = stream.read(64)
        if prefix.startswith(ANDROID_BOOT_MAGIC):
            result["format"] = "android_boot_image"
            if len(prefix) >= 44:
                header_version = struct.unpack_from("<I", prefix, 40)[0]
                result["boot_header_version"] = header_version
                result["kernel_size_bytes"] = struct.unpack_from("<I", prefix, 8)[0]
                ramdisk_offset = 12 if header_version >= 3 else 16
                result["ramdisk_size_bytes"] = struct.unpack_from("<I", prefix, ramdisk_offset)[0]
            return result
        sparse = inspect_sparse_header(stream)
        if sparse:
            result.update(sparse)
            return result
        stream.seek(1080)
        ext4_magic = stream.read(2)
        if ext4_magic == b"\x53\xef":
            result["format"] = "raw_ext4_candidate"
            return result
        stream.seek(1024)
        erofs_magic = stream.read(4)
        if erofs_magic == b"\xe2\xe1\xf5\xe0":
            result["format"] = "raw_erofs_candidate"
            return result
    result["format"] = "unrecognized_or_container_image"
    return result


def inspect_archive(path: Path) -> dict:
    with zipfile.ZipFile(path) as zf:
        infos = zf.infolist()
        if len(infos) > MAX_ENTRIES:
            raise ValueError(f"archive has too many entries ({len(infos)} > {MAX_ENTRIES})")
        unsafe = [info.filename for info in infos if not safe_member_name(info.filename)]
        total_uncompressed = sum(info.file_size for info in infos)
        if total_uncompressed < 0:
            raise ValueError("invalid uncompressed size metadata")

        names = {info.filename for info in infos}
        lower_names = {name.lower() for name in names}
        images = []
        for info in infos:
            base = PurePosixPath(info.filename).name.lower()
            if base in PARTITION_NAMES:
                images.append(inspect_image(zf, info))

        metadata = {}
        for candidate in (
            "META-INF/com/android/metadata",
            "android-info.txt",
            "META-INF/com/google/android/updater-script",
        ):
            if candidate in names:
                info = zf.getinfo(candidate)
                if info.file_size <= MAX_METADATA_BYTES:
                    with zf.open(info) as stream:
                        metadata[candidate] = stream.read(MAX_METADATA_BYTES).decode("utf-8", "replace")

        payload_present = any(name.endswith("/payload.bin") or name == "payload.bin" for name in lower_names)
        ota_metadata_present = any("meta-inf/com/android/metadata" == name for name in lower_names)
        return {
            "archive": str(path),
            "archive_bytes": path.stat().st_size,
            "entry_count": len(infos),
            "total_uncompressed_bytes": total_uncompressed,
            "unsafe_entry_names": unsafe,
            "payload_bin_present": payload_present,
            "ota_metadata_present": ota_metadata_present,
            "partition_images": images,
            "metadata": metadata,
            "assessment": (
                "REJECT: unsafe archive paths found"
                if unsafe else
                "INSUFFICIENT: archive structure inspected; VPhoneOS image/boot compatibility is unknown"
            ),
            "limitations": [
                "No archive entries were extracted.",
                "A standard Android OTA or device-targeted ROM is not automatically compatible with VPhoneOS.",
                "This report does not validate signatures, device trees, kernel compatibility, partition mapping, or bootability.",
                "No install, flash, guest-engine call, or host-device modification is performed.",
            ],
        }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Android ROM/OTA ZIP to inspect")
    parser.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    args = parser.parse_args()
    if not args.archive.is_file():
        parser.error(f"not a file: {args.archive}")
    try:
        report = inspect_archive(args.archive)
    except (OSError, zipfile.BadZipFile, ValueError, struct.error) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Archive: {report['archive']}")
        print(f"Entries: {report['entry_count']}")
        print(f"payload.bin: {'yes' if report['payload_bin_present'] else 'no'}")
        print(f"Unsafe paths: {len(report['unsafe_entry_names'])}")
        for image in report["partition_images"]:
            print(f"- {image['name']}: {image['format']} ({image['uncompressed_bytes']} bytes)")
        print(report["assessment"])
        for limitation in report["limitations"]:
            print(f"NOTE: {limitation}")
    return 1 if report["unsafe_entry_names"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
