# Android 16/17 and external ROM feasibility

**Research checked: 2026-11-30.** This report separates VPhoneOS vendor support from Android's generic test-image availability and third-party ROM builds.

## 1. VPhoneOS guest systems

The current VPhoneOS guide, updated 2026-11-16, lists Android 15, 12, 10, and 7 as virtual guest systems. It documents 64-bit and Mixed app architectures for Android 15/12/10, and 32-bit, Mixed, and 64-bit for Android 7. Mixed is the vendor's option for compatible 32-bit and 64-bit apps. It also states that availability depends on the app version, host phone, and account/Premium access.

Sources:
- [VPhoneOS Android guest setup guide](https://www.vphoneos.com/help/android/android-versions/)
- [VPhoneOS download and availability guide](https://www.vphoneos.com/help/android/download/)
- [VPhoneOS 32-bit app guide](https://web.vphoneos.com/help/android/32bit-android/)

The vendor's public guide does not list Android 16 or Android 17 as VPhoneOS guest choices. The presence of Android 16 device-profile strings in the APK is not evidence of a bootable Android 16 guest image.

## 2. Android 16 and 17 images exist, but they are not VPhoneOS images

Google's Android Developer GSI release page currently lists Android 17 stable and preview GSIs, Android 16 stable GSIs, and ARM64/x86_64 image variants. The page explicitly describes GSIs as developer app-validation/development images and says not to redistribute them or use them outside the individual download license terms.

Google's GSI documentation describes GSIs as generic AOSP system images for Treble-compliant Android devices. It requires device compatibility conditions such as an unlocked bootloader and full Treble compliance, and explains that vendor/VNDK and CPU architecture compatibility matter. These are device-flashing/app-testing assumptions, not VPhoneOS's undocumented virtual hardware contract.

Sources:
- [Android GSI releases](https://developer.android.com/topic/generic-system-image/releases)
- [Android GSI requirements and documentation](https://developer.android.com/topic/generic-system-image)

**Conclusion:** Android 16/17 GSI availability does not provide a VPhoneOS guest ROM, kernel, ramdisk, virtual-device configuration, partition layout, or asset-pack registration. Adding a version selector or ROM ID would be cosmetic and unsafe without those pieces.

## 3. LineageOS 22.2 / Android 15

A third-party repository publishes an **unofficial** LineageOS GSI build and includes a 22.2 release. Its release notes identify the package as unofficial, limit the target to A/B devices, and state that its EROFS variant requires kernel 5.4+ plus corresponding fstab entries. Those are concrete physical-device assumptions that have not been matched to VPhoneOS's guest engine.

Source:
- [Unofficial LineageOS GSI releases (including 22.2)](https://github.com/MisterZtr/LineageOS_gsi/releases)

A LineageOS 22.2 system image being based on Android 15 does not make it interchangeable with VPhoneOS's own Android 15 guest image. Android API level alone is insufficient.

## 4. What the VPhoneOS 5.2.6 APK actually exposes

The vendor's public Import&Export guide documents transfer categories for Apps, Pictures, and Files into an already-running virtual phone. It does not document arbitrary guest-ROM installation.

Source:
- [VPhoneOS setup and Import&Export guide](https://web.vphoneos.com/help/android/android-versions/)

The supplied 5.2.6 DEX/native analysis further narrows the built-in image path:

- \`RomManager.extractRom(ExtractRomCallback)\` obtains the current instance configuration and app context.
- It calls native \`registerInfo(...)\` with the current ROM version and ABI flags, Android \`AssetManager\`, app resource/package paths, app version information, app directories, native library directory, instance/snapshot IDs, and the current config's backup-file path.
- It does not receive a caller-selected ROM URI or arbitrary ROM archive path.
- \`notifyExtractRom\` receives a success flag and callback; it is an extraction-completion bridge, not a generic importer.
- The normal guest-image catalogue uses VPhoneOS-managed \`androidfs_..._32.7z\` / \`_64.7z\` assets and asset-pack/download resolution.

Exact native library:
- \`libVPhoneGaGaLib.so\`
- SHA-256: \`04ae57b3f4cff463a90fc705a74eafcd5d9022b433e4d7dc67c4e405fb33f9ef\`

This is direct evidence that the observed extraction/registration route is designed around VPhoneOS-managed images and app/instance context. It is not a general external-ROM import API.

## 5. What remains required for a real importer

A safe importer cannot be completed from the currently available evidence. It needs:

1. A legally usable VPhoneOS guest image and its complete archive listing/metadata.
2. The full native image contract: filesystem/archive format, partition names, sparse-image handling, kernel/ramdisk/boot requirements, fstab, virtual hardware expectations, and integrity checks.
3. A confirmed native entry point that accepts an app-private caller-supplied image path, or vendor documentation/source for a supported extension point.
4. A disposable VPhoneOS test instance and a compatible test image that can prove boot success.
5. A safe conversion/validation path for LineageOS GSI packages, with rejection of device-specific packages that cannot match the virtual hardware.

A UI picker alone would not import a ROM. A DEX-only patch cannot supply a missing kernel, boot chain, virtual-device configuration, or proprietary image format. No generic importer, fake Android 16/17 option, VIP bypass, rewarded-ad bypass, or host-device flashing behavior will be added.

## Current status

| Area | Result |
|---|---|
| Android 15 VPhoneOS guest | Vendor-documented; per-device runtime testing still needed |
| Mixed 32-bit/64-bit apps | Vendor-documented for listed guest versions; app-specific testing still needed |
| Android 16/17 GSIs | Available for developer testing; not VPhoneOS guest support |
| LineageOS 22.2 GSI | Unofficial third-party image; VPhoneOS compatibility unknown |
| External ROM import | No supported importer entry point or image contract found |
| Safe next step | Recover a VPhoneOS-managed guest image and decode its format/boot contract before attempting conversion |
