# Native backup and guest-image path: second analysis pass

## Scope and exact input

This pass re-opened the supplied VPhoneOS 5.2.6 split APK set and extracted the ARM64 native library from `split_config.arm64_v8a.apk`.

- Library: `lib/arm64-v8a/libVPhoneGaGaLib.so`
- SHA-256: `04ae57b3f4cff463a90fc705a74eafcd5d9022b433e4d7dc67c4e405fb33f9ef`
- ELF: AArch64, Android API 23 minimum, NDK r27
- Analysis: exported-symbol inspection, native disassembly, and embedded-string inspection
- Runtime validation: not performed

This note records evidence from this exact library only. Addresses below are virtual addresses in this build and are not stable patch offsets.

## 1. Backup JNI surface

The library exports these relevant JNI functions:

| Function | Address | Size | What the boundary establishes |
|---|---:|---:|---|
| `RomManager.nativeBackupRom` | `0x6a45e0` | 5,228 bytes | Starts a native backup operation using Java-supplied values and a completion context |
| `RomManager.checkBackupFile` | `0x6a5a4c` | 228 bytes | Passes a candidate backup through a native backup-validation/parser object |
| `RomManager.checkBackupFileIs64bit` | `0x6a5b30` | 368 bytes | Parses backup metadata and maps ELF machine identifiers to 32/64-bit/unknown |
| `RomManager.extractConfigFromBackupFile` | `0x6a5ca0` | 332 bytes | Passes backup and output/config arguments to a native extraction helper |
| `RomManager.nativeCloneRom` | `0x6a5f10` | 3,144 bytes | Native instance-clone operation |
| `RomManager.upgradeToSharedPartition` | `0x6a6be8` | 384 bytes | Native migration/upgrade operation involving shared partition storage |

The validation and extraction JNI wrappers share a lazily initialized native helper object. The wrappers convert Java strings/arguments, call internal native methods, and clean up temporary string storage. The backup architecture wrapper maps ELF `e_machine` values 3 and 40 to 32-bit, 62 and 183 to 64-bit, and other values to unknown (-1).

This is consistent with a VPhoneOS-specific backup format whose metadata can be inspected before restore. It does not establish compatibility with Android OTA ZIPs, GSIs, or device-targeted ROM packages.

## 2. Backup worker boundary

`nativeBackupRom` creates a native operation context (0x58 bytes in this build), initializes a semaphore, converts several Java arguments, and calls an internal worker routine at `0x68a5d8`. It then checks worker status and coordinates completion/cleanup through the context.

The worker routine is large and contains obfuscated string construction. This pass has not yet fully recovered its control flow or proven which archive commands belong to this exact backup operation. Therefore:

- The JNI boundary proves that a native backup worker is started.
- The semaphore/context setup proves asynchronous or worker-style coordination.
- It does not yet prove the exact set of files included in the backup.
- It does not yet prove the archive's complete member layout, compression method, or restore semantics.

## 3. Archive and image strings: evidence versus interpretation

The library contains these relevant embedded strings:

- `androidfs_%d.%d.%d_%d.7z`
- `%s/%s/androidfs.bin`
- `/androidfs.bin`
- `/androidfs_version.xml`
- `%s/config/androidfs_version.xml`
- `%s/shared_androidfs`
- `%s/shared_androidfs/%s`
- `%s/shared_androidfs/%s_%s_%u_%lu_%s_readonly.bin`
- `%s/instance%d/config`
- `%s/boot.img`
- `%s/new_boot.img`
- `7za a %s -y -tzip -ir!%s/*.*`
- `7za a -y -tzip -r `

The first group is strong evidence that the engine uses versioned Android filesystem assets, a canonical `androidfs.bin` path, version metadata, per-instance configuration, and shared read-only filesystem storage. The boot-image strings show that the engine also has boot-image-related file paths.

The 7-Zip command strings indicate that ZIP creation functionality is present somewhere in the native library. Their exact call-site relationship to `nativeBackupRom` has not yet been established, so this report does not claim that either command is the backup writer or that the guest image is itself a ZIP.

## 4. What this says about a possible importer

The current evidence describes at least three distinct operations:

1. **Bundled guest-image preparation:** VPhoneOS-managed assets are registered through the app's asset/config context and prepared by the native engine.
2. **VPhoneOS backup restore:** a backup-specific parser checks the archive and architecture, and a separate native helper extracts saved configuration.
3. **Guest boot-image handling:** a separate helper exposes a boot-image flash/validation path.

No exported JNI method found in this pass clearly accepts a caller-selected arbitrary ROM archive and creates a new guest from it. The backup restore API accepts backup-oriented arguments; the bundled-image registration path receives app-owned asset context. The boot-image helper does not establish a generic ROM installer.

A custom-ROM importer therefore remains blocked until the native helper call graph and actual guest image contents establish a conversion contract or a caller-supplied-image entry point.

## 5. Next reverse-engineering tasks

1. Recover the complete control flow of the internal worker called by `nativeBackupRom`, including its obfuscated strings and helper calls.
2. Trace the internal parser called by `checkBackupFile` and identify the exact archive metadata it validates.
3. Trace the helper called by `extractConfigFromBackupFile` to identify which config files are extracted and how paths are selected.
4. Map call sites for the `androidfs.bin`, `androidfs_version.xml`, and `shared_androidfs` strings.
5. Establish whether the boot-image helper is used only for replacing a kernel/boot image in an existing guest or participates in initial guest creation.
6. Compare the resulting contract with a legally usable VPhoneOS guest image before writing any conversion or import code.

## Decision

Do not add a ROM-import button or route arbitrary ROM files into the backup or boot-image APIs. The safe next step is further native call-graph recovery and a real image-format comparison. No Android 16/17 guest support or LineageOS compatibility is claimed by this analysis.
