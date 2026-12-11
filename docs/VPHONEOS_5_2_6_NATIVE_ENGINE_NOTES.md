# VPhoneOS 5.2.6 native-engine findings

Date: 2026-12-10

## Exact artifact examined

The user-provided file was an Android App Bundle archive (\`.apks\`), not a VPhoneOS guest backup.

- Bundle: \`VPhoneOS_com,yoyo,snake,rush_5,2,6.apks\`
- Package: \`com.yoyo.snake.rush\`
- Version name/code: \`5.2.6\` / \`6956\`
- Minimum SDK: \`32\`
- Target SDK: \`36\`
- Contains \`base.apk\` and \`split_config.arm64_v8a.apk\`
- SHA-256 of extracted \`base.apk\`: \`a0b2cf5e7014bc487e932a13c71613fbac07a484f89480b95dca1d88af2d81e3\`
- SHA-256 of extracted ARM64 split: \`e2858ebe33ddf97fcee1fa7c512498791972f57a90c80ce7ac767b4c59e4c014\`
- SHA-256 of \`libVPhoneGaGaLib.so\`: \`04ae57b3f4cff463a90fc705a74eafcd5d9022b433e4d7dc67c4e405fb33f9ef\`

The base APK's assets directory does not contain a root \`androidfs_*.7z\` guest image. This bundle therefore provides the exact host app and native engine for analysis, but not the guest filesystem or a per-instance backup.

## Native library inventory

The ARM64 split contains \`libVPhoneGaGaLib.so\`, an AArch64 ELF shared library built for Android API 23. The ELF dynamic symbol table retains exported JNI names for the ROM manager, including:

- \`RomManager.registerInfo\`
- \`RomManager.notifyExtractRom\`
- \`RomManager.nativeBackupRom\`
- \`RomManager.checkBackupFile\`
- \`RomManager.checkBackupFileIs64bit\`
- \`RomManager.extractConfigFromBackupFile\`
- \`RomManager.nativeCloneRom\`
- \`RomManager.upgradeToSharedPartition\`
- \`RomManager.deleteUnusedSharedPartitions\`
- \`RomManager.deleteOldDownloadedROMs\`
- \`RomManager.deleteAllDownloadedROMs\`
- \`RomManager.nativeCleanupFileSystem\`

This is stronger evidence than method declarations alone: the matching native entry points are present in the exact 5.2.6 ARM64 engine.

## Guest filesystem naming and layout clues

The native binary contains these relevant strings:

- \`androidfs_%d.%d.%d_%d.7z\`
- \`%s/%s/androidfs.bin\`
- \`/androidfs.bin\`
- \`/androidfs_version.xml\`
- \`%s/config/androidfs_version.xml\`
- \`%s/shared_androidfs\`
- \`%s/shared_androidfs/%s\`

The evidence supports a versioned, architecture-qualified compressed guest asset that is resolved into an \`androidfs.bin\` filesystem object. The engine also has a shared-Android-filesystem path and a separate per-instance configuration area.

The strings do **not** reveal the complete archive member list, binary filesystem format, partition table, or whether \`androidfs.bin\` is a raw block image, filesystem container, or vendor-specific structure. Those questions remain open until an actual guest asset can be inspected or the relevant native routines can be fully reconstructed.

## Backup and restore entry points

The native binary exports dedicated JNI entry points for backup and restore metadata:

- \`nativeBackupRom\`: native backup operation, accepting the instance/version and path/callback inputs supplied by the Java layer.
- \`checkBackupFile\`: native backup-file identification/version check.
- \`checkBackupFileIs64bit\`: native ABI check using the internal disk directory, backup path, and ROM version.
- \`extractConfigFromBackupFile\`: extracts per-instance configuration from a backup to a requested output path.
- \`nativeCloneRom\`: separate native guest-cloning operation.

The \`checkBackupFileIs64bit\` wrapper passes the result of an internal parser through a small machine-type mapping. The observed values map to ELF \`e_machine\` identifiers: \`3\` (x86) and \`40\` (32-bit ARM) return 32-bit; \`62\` (x86-64) and \`183\` (AArch64) return 64-bit; unrecognized values return \`-1\`. This is strong evidence that the native backup inspection path examines architecture metadata from data associated with the backup, although the wrapper alone does not establish exactly which archive member contains that metadata.

The native backup entry point constructs a callback/worker context and uses a semaphore to coordinate completion. The internal worker is large and contains obfuscated string construction. Its full archive-writing behavior has not yet been reconstructed. Do not infer that every generic 7-Zip command string embedded elsewhere in this library is necessarily the command used by this backup worker.

## Boot image support is not a full ROM importer

The library exports \`VPhoneGaGaLibHelper.flashBootImage(instanceId, path)\`. The same binary contains boot-image validation strings for:

- boot magic;
- kernel size and offset;
- ramdisk size and offset;
- \`new_boot_temp.img\`;
- explicit failures for missing/invalid kernel and ramdisk data.

This proves the engine has a boot-image validation/flash path. It does not prove that it can create a fresh guest from a GSI, install a system/vendor partition set, adapt a device-specific kernel, or accept arbitrary custom-ROM archives.

## What this changes

1. The supplied artifact lets us analyze the exact 5.2.6 ARM64 engine rather than relying only on an older decompiled client snapshot.
2. The guest filesystem naming and shared-filesystem layout are now corroborated directly by the native binary.
3. Backup identification includes an architecture check consistent with ELF machine identifiers.
4. Backup config extraction and guest cloning are first-class native operations, but the internal archive schema remains unknown.
5. The uploaded artifact is not itself a guest backup and contains no root-level Android guest archive.
6. Android 16/17 host compatibility and Android 16/17 guest support are separate questions. The bundle's target SDK 36 does not prove that a guest Android 16 image exists or that the engine can boot one.
7. An arbitrary Android GSI or LineageOS OTA must not be relabeled as an \`androidfs_*.7z\` asset. The native format and boot/runtime contract are not established.

## Remaining work

- Reconstruct the native backup parser and config extractor sufficiently to identify expected archive members and metadata.
- Inspect an authorized \`androidfs_*.7z\` asset if one becomes publicly available or is supplied by the user.
- Compare a disposable user-created guest backup with the matching guest asset.
- Validate any importer only against a disposable guest and a rollback path.

No guest disk was modified, no archive was forged, and no device runtime test was performed as part of this static analysis.
