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


## 6. Config-extraction helper: additional control-flow evidence

The JNI wrapper at `0x6a5ca0` converts three Java string arguments, passes all three to the internal helper at `0x690754`, and returns the helper's low-bit boolean result. The wrapper also lazily initializes the shared native helper object before dispatch.

The internal helper provides more concrete evidence about its setup phase:

- It reads the first supplied string and passes it, together with the current `time()` value, to a bounded formatting routine.
- The resulting path is checked for length and then passed to `mkdir(path, 0x1f8)`; `0x1f8` is octal `0770`.
- A successful directory creation branches into a longer processing path. A failed creation follows a separate path that checks native/global state and eventually returns a boolean.
- The processing path performs separator/marker searches on constructed path text and invokes additional internal helpers. The three Java strings are not interchangeable: the wrapper converts them separately and passes them in a fixed order.
- This helper does not call a visible 7-Zip or ZIP extraction API in the disassembled body. The earlier embedded 7-Zip strings therefore remain unlinked to this operation.

This narrows the interpretation: `extractConfigFromBackupFile` is not simply a direct archive-unpack wrapper. It establishes a time-derived working/output directory and then delegates further path/config processing to internal helpers. The exact directory naming format and the exact config members still require complete recovery of the obfuscated format string and downstream helper behavior.

## 7. Remaining limits after this pass

The helper's large obfuscated string blocks and downstream internal calls are not yet fully decoded. In particular, this pass does **not** establish:

- the precise meaning of each of the three Java string parameters;
- the exact files copied or extracted;
- whether a backup archive is unpacked by this helper or by another worker;
- a caller-supplied arbitrary-ROM import route.

The next useful target is the validation path behind `checkBackupFile`, followed by the worker at `0x68a5d8`. Until those are traced, no custom-ROM installation path should be implemented against this API.


## 8. Backup-file check: parser boundary and path-token handling

The JNI wrapper at `0x6a5a4c` converts one Java string, initializes/reuses the same native helper object, and passes the UTF string to the internal routine at `0x68e7d8`. Its result is returned to Java as a boolean.

The internal routine at `0x68e7d8` constructs additional obfuscated constants, then performs bounded string searches and parsing on the supplied text:

- It searches for the character `A`, uses the first and last matching positions to split/trim the string, and scans backward over trailing `*` marker bytes.
- It compares the resulting leading bytes against fixed 32-bit constants before passing the parsed segment and associated context to another internal routine at `0x1fec4c`.
- The visible body does not directly call a ZIP/7-Zip extraction function or a filesystem open/read API. That does not rule out work in the downstream internal routine, but it means the parser boundary alone is not proof of archive-content validation.

This is evidence that `checkBackupFile` performs a VPhoneOS-specific textual/token validation step before delegating. It is not enough to identify the backup container format or prove that a generic Android ROM package is accepted. The exact grammar of the token and the downstream routine's behavior remain unresolved.


## 9. Backup worker: filesystem checks and temporary-file cleanup

A further pass over the worker called by `nativeBackupRom` at `0x68a5d8` shows several concrete filesystem operations in addition to its obfuscated path parsing:

- It normalizes/parses constructed path text using delimiter searches and the same trailing-marker handling seen in the backup-file check helper.
- It calls `access(path, F_OK)` on a constructed path to test whether an entry exists.
- A later stage constructs a second path with a four-byte suffix written as the literal bytes `6b 6e 2e 6c` (ASCII `kn.l` in memory order), then calls `access(path, R_OK)`.
- If the subsequent internal validation/helper calls succeed, the worker calls `unlink` on the temporary path and stores path/string state in an internal result structure. Failure paths branch to cleanup and release temporary string allocations.
- The worker delegates important work to internal routines including `0x216aa8` and `0x205dec`. Their full semantics have not been established in this pass.

These calls establish existence/readability checks and temporary-file cleanup. They do **not** identify the archive writer, prove the exact backup payload layout, or show that the worker accepts arbitrary Android ROM images. No direct ZIP/7-Zip extraction call was identified in the inspected worker body; the embedded archive-command strings remain unassigned to this call path.

The next step is to trace the internal helpers at `0x216aa8` and `0x205dec` and map the worker's constructed path strings before assigning meanings to the temporary suffix or result structure.
