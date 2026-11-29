# Patch implementation blockers

This repository now uses the official Morphe Gradle plugin and project layout conventions, but it is not yet a functional patch bundle.

## What must be resolved before bytecode edits

1. Obtain a reliable, fully decompilable copy of the complete installed VPhoneOS 5.2.6 split APK set. The base APK is readable; the separate 63 MB APK upload has ZIP read errors.
2. Finish DEX decompilation and inspect method bodies/signatures for `RomManager.checkIs64bit`, `checkBackupFileIs64bit`, `extractRom`, `cloneRom`, `RomVersionReqManager.isStartAllowed`, `SettingRomActivity.popSelectRomDialog`, and the instance start/import paths.
3. Determine whether each requested feature is app UI/configuration or requires changes to the native guest engine/kernel.
4. Add narrowly scoped fingerprints for package `com.yoyo.snake.rush`, version `5.2.6` (version code 6956), and test fingerprint uniqueness.
5. Complete the Gradle wrapper files, build with the Morphe template's `./gradlew buildAndroid` workflow, and apply the resulting MPP to a disposable test copy.
6. Verify behavior on a test device before advertising compatibility.

## Explicit non-goals

- No fake Android 16/17 version selector.
- No claim that ARM32/ARM64 app libraries imply all guest OS images support both ABIs.
- No VIP, subscription, rewarded-ad, or required-access bypass.
- No generic flash of physical-device ROM ZIPs into a virtual guest.
- No patch release until a reproducible build and test report exist.

## Morphe integration

The build files follow the Morphe template conventions and use the official Gradle plugin. The upstream template requires development on `dev`, local MPP builds with `./gradlew buildAndroid`, and generated release metadata to be managed by its release workflow. Do not hand-create generated patch lists or release assets.
