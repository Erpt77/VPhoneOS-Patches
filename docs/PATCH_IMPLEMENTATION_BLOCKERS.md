# Patch implementation blockers

This repository contains Morphe Gradle configuration, an extension-module scaffold, static APK research, and a GitHub Actions build-validation workflow. It is **not yet a functional patch bundle** and no installable MPP has been verified.

## Newly confirmed vendor behavior

The current official VPhoneOS guide lists Android 15, 12, 10, and 7 guest systems. Android 15/12/10 offer 64-bit or Mixed app architecture; Android 7 offers 32-bit, Mixed, or 64-bit. Mixed is the documented 32-bit + 64-bit app mode. Android 16/17 are not listed in the guide reviewed on 2026-11-29. Premium requirements apply to several configurations and must not be bypassed.

See [OFFICIAL_GUEST_SUPPORT_MATRIX.md](OFFICIAL_GUEST_SUPPORT_MATRIX.md).

## Current target and fallback

- Primary analyzed target: VPhoneOS 5.2.6, package `com.yoyo.snake.rush`, version code 6956. Its supplied .apks hashes are in `DEX_STATIC_FINDINGS.md`.
- Older candidate: VPhoneOS 4.13.2 (version code 5672), listed by a third-party archive as both arm64-v8a and armeabi-v7a variants. This is a lead only; the XAPK has not been downloaded or verified in this environment. Do not create a patch fingerprint for it from listing metadata alone.
- The earlier 5.2.6 upload is not mounted in the current execution environment. The previous static-analysis notes and hashes are available, but the actual DEX/native binaries cannot be reopened or re-tested here.

## What must be resolved before bytecode edits

1. Obtain a reliable, fully decompilable copy of a complete installed VPhoneOS split APK set (5.2.6 preferred; 4.13.2 is a fallback candidate).
2. Re-run APK certificate and SHA-256 verification against the actual bytes.
3. Finish DEX decompilation and inspect method bodies/signatures for `RomManager.extractRom`, `cloneRom`, `SettingRomActivity.popSelectRomDialog`, ad placement methods, and instance start/import paths.
4. Re-open the exact native library and verify `registerInfo` / `notifyExtractRom`; recover the image container and boot contract before designing an importer.
5. Determine which features are app UI/configuration versus native guest-engine functionality.
6. Add narrowly scoped Morphe fingerprints for exact verified builds and test uniqueness/fail-closed behavior.
7. Run the repository's `Validate Morphe build scaffold` GitHub Actions workflow; fix build issues from its logs before claiming an MPP build.
8. Apply the resulting MPP to a disposable copy and test install, launch, guest creation, boot, import, and rollback on-device.

## Feature feasibility

| Requested feature | Current evidence | Feasibility |
|---|---|---|
| Android 16/17 guest OS | Not listed in current vendor guest OS guide; no verified images or engine support | Not a DEX-only patch |
| ARM32 + ARM64 guest apps | Vendor documents Mixed mode for supported systems; host split contents alone do not prove per-guest support | Must test per OS/device |
| External custom ROM import | No general-purpose ROM importer found; backup restore is VPhoneOS-specific | Requires native image contract and likely engine work |
| LineageOS 22.2 / Android 15 | No proof that standard device-targeted builds match VPhoneOS virtual hardware | Evaluation only |
| Remove non-essential promotional clutter | Ad helper classes identified, but exact ad placement method bodies are not currently available | Possible only after safe fingerprints are recovered |
| Remove rewarded-ad or Premium gates | These are access/entitlement checks | Explicitly out of scope |

## Explicit non-goals

- No fake Android 16/17 version selector.
- No forcing architecture flags or bypassing engine checks.
- No VIP/subscription unlocks or rewarded-ad bypasses.
- No generic flash of physical-device ROM ZIPs into a virtual guest.
- No patch release until a reproducible MPP build and test report exist.

## Morphe integration

The repository uses the official Morphe Gradle plugin and has a build-validation workflow on `dev`. The upstream template's documented local MPP task is `./gradlew buildAndroid`. The workflow currently uses a provisioned Gradle installation to validate the build configuration; it is not a substitute for a tested wrapper or a functional VPhoneOS patch.
