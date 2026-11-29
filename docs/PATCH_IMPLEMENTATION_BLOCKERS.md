# Patch implementation blockers

This repository now uses the official Morphe Gradle plugin and project layout conventions, but it is not yet a functional patch bundle.

## What must be resolved before bytecode edits

1. Obtain a reliable, decompilable copy of the complete installed VPhoneOS 5.2.6 split APK set.
2. Decompile all nine DEX files and map the exact ROM-selection, ROM-import, guest-start, architecture-selection, and promotion-display methods.
3. Determine whether a requested feature is app UI/configuration or requires changes to the native guest engine/kernel.
4. Add narrowly scoped fingerprints for the exact 5.2.6 package/version and test fingerprint uniqueness.
5. Build with the Morphe template's `./gradlew buildAndroid` workflow and apply the resulting MPP to a disposable test copy.
6. Verify behavior on a test device before advertising compatibility.

## Explicit non-goals

- No fake Android 16/17 version selector.
- No claim that ARM32/ARM64 app libraries imply all guest OS images support both ABIs.
- No VIP, subscription, rewarded-ad, or required-access bypass.
- No generic flash of physical-device ROM ZIPs into a virtual guest.
- No patch release until a reproducible build and test report exist.

## Morphe integration

The build files follow the Morphe template conventions and use the official Gradle plugin. The upstream template requires development on `dev`, local MPP builds with `./gradlew buildAndroid`, and generated release metadata to be managed by its release workflow. Do not hand-create generated patch lists or release assets.
