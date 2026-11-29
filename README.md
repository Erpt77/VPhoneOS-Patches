# VPhoneOS Patches

Independent experimental patches and compatibility research for VPhoneOS. This project is not affiliated with or endorsed by VPhoneOS or Morphe.

**Current status: Morphe Gradle scaffolding and static APK reconnaissance are in place; no functional patch or installable .mpp bundle has been built or device-tested.**

## Goals

- Investigate support for Android 16, Android 17, and later guest OS releases when compatible system images and virtualization support exist.
- Verify ARM32 and ARM64 guest/application support independently for every guest OS. Host APK libraries are not proof of guest ABI support.
- Design a safe local custom-ROM import workflow, initially evaluating LineageOS 22.2 (Android 15).
- Improve the app experience by removing non-essential, non-rewarded promotional clutter where technically and legally appropriate. This project will not bypass VIP/subscription entitlements, rewarded-ad requirements, or other access controls.

## Important limitations

A Morphe patch changes an Android application package. It cannot create a missing guest OS image, add kernel/virtualization features that the app's engine does not implement, or convert an incompatible ROM into a bootable image. Android version and ABI options must only be exposed after validation.

Custom ROM import is an investigation target, not a claim of current support. ROM formats, partition layouts, boot images, device configuration, kernel interfaces, and licensing vary. The initial implementation must reject unsupported images safely and never flash or overwrite the host Android system.

## Development

The `dev` branch contains initial configuration aligned with the official [Morphe patches template](https://github.com/MorpheApp/morphe-patches-template): the Morphe Gradle plugin, version catalog, patch build configuration, and extension shrinker rules. The upstream workflow uses `./gradlew buildAndroid` to produce an MPP after the required source and build-wrapper files are present. The current repository is not yet verified to build.

See:
- [APK static findings](docs/DEX_STATIC_FINDINGS.md)
- [Technical status](docs/TECHNICAL_STATUS.md)
- [Morphe API and VPhoneOS patch targets](docs/MORPHE_API_NOTES.md)
- [Guest capability and ROM-selection trace](docs/GUEST_CAPABILITY_TRACE.md)
- [Native engine findings](docs/NATIVE_ENGINE_FINDINGS.md)
- [Guest image registration and extraction](docs/GUEST_IMAGE_REGISTRATION.md)
- [Implementation blockers](docs/PATCH_IMPLEMENTATION_BLOCKERS.md)
- [Roadmap](docs/ROADMAP.md)

## Planned modules

| Module | Status |
|---|---|
| APK fingerprint and package/version identification | Initial inventory done; signing certificate still needed |
| Android 16/17 guest OS integration | Research only |
| Per-OS ARM32/ARM64 capability validation | Host probes and native ROM metadata checks traced; guest validation pending |
| External ROM import and validation | Research only |
| LineageOS 22.2 / Android 15 compatibility evaluation | Research only |
| Non-essential ad/promo UI cleanup | Not implemented |
| Morphe .mpp bundle and CI release | Not implemented |

## Safety and integrity

- No VIP/subscription unlocks or rewarded-ad bypasses.
- No bundled proprietary ROM images or VPhoneOS APKs.
- No unsupported OS/ABI options advertised as working.
- Back up virtual machine data before testing experimental changes.
- Every patch must be fingerprinted to known app versions and fail closed on unknown builds.

## Contributing

Please include the exact VPhoneOS version, APK fingerprint, guest OS image details, ABI, device/host architecture, and reproducible test results. Mark untested functionality as experimental.
