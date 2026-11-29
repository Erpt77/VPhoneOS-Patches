# Technical status

## Baseline supplied for this project

- Application version reported by the supplied backup: VPhoneOS 5.2.6.
- Backup format: split APK set (.apks).
- Base package file: `base.apk`.
- Architecture split: `split_config.arm64_v8a.apk`.
- The base APK contains nine DEX files.

## What the inventory does and does not establish

A split named `arm64_v8a` describes the host-side APK split. It does not prove that virtual guest Android systems can run both 32-bit and 64-bit applications.

Native translation libraries, if present, are only evidence that code for translation exists in the host package. Their call sites, initialization conditions, supported guest ABIs, and per-OS compatibility must be traced before any capability can be claimed.

## Required reverse-engineering work

1. Identify the exact package name, version code, signing certificate, and SHA-256 hashes for every split.
2. Map DEX classes and native libraries responsible for guest image discovery, download, installation, boot, and ABI selection.
3. Determine whether guest images are downloaded separately and identify their manifests and integrity checks.
4. Trace the guest kernel/userspace ABI configuration for every offered OS version.
5. Locate ad-related UI entry points and distinguish ordinary promotional placements from rewarded-ad gates and subscription entitlements.
6. Build a version-specific Morphe patch only after stable fingerprints and safe hook points are verified.

## Custom ROM import requirements

A future importer should:

- Use Android's document picker and accept only explicitly supported archive/image formats.
- Inspect archive contents without extracting untrusted paths (reject path traversal, symlinks, oversized entries, malformed metadata, and decompression bombs).
- Verify checksums when supplied and show the source and detected ROM build.
- Detect architecture, Android API level, partition scheme, boot image/kernel requirements, and required vendor components where possible.
- Keep imported files in app-private storage and preserve the original.
- Refuse installation unless the VPhoneOS engine's documented image contract is satisfied.
- Provide a rollback/backup path and never touch the host device's boot/system partitions.

LineageOS 22.2 (Android 15) is an evaluation target only. A normal device-targeted LineageOS package is not automatically compatible with VPhoneOS's virtual hardware.

## Patch status

No DEX/native method has been modified yet. No .mpp has been generated. No guest OS or ROM has been boot-tested. This document intentionally distinguishes inventory from verified runtime capability.
