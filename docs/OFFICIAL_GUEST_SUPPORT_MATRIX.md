# Official VPhoneOS guest-system support matrix

**Research checked: 2026-11-30.** This file records the current vendor-published guest OS choices and access notes. It is not proof that every phone or app build exposes every option.

Primary source: [VPhoneOS — Set up an Android 15 virtual machine](https://web.vphoneos.com/help/android/android-versions/) (official guide, updated 2026-11-16).

## Vendor-published matrix

| Guest Android version | App architecture choices | Vendor-published access note |
|---|---|---|
| Android 15 | 64-bit or Mixed | Premium required |
| Android 12 | 64-bit or Mixed | Premium required |
| Android 10 | 64-bit or Mixed | Premium required |
| Android 7 | 32-bit, Mixed, or 64-bit | 64-bit-only requires Premium; check app UI for other options |

The vendor defines **Mixed** as supporting compatible 32-bit and 64-bit apps within that guest system. It does not mean every application will work: Android API level, app ABI, Google services, graphics, and host-device support can still matter.

The vendor's download guide also says that available guest systems depend on the app version, host phone, and Premium access: [VPhoneOS download and installation guide](https://www.vphoneos.com/help/android/download/).

## Consequences for this patch project

1. **Android 15 is already an official guest option in current VPhoneOS documentation.** The patch must not present it as a new capability or duplicate the vendor's selector.
2. **Android 16 and Android 17 are not listed as supported VPhoneOS guest systems** in the vendor guide updated 2026-11-16. Google's GSI release page does list Android 16 and Android 17 developer images, but Google's own documentation describes GSIs as developer app-validation images for Treble-compliant devices. They are not VPhoneOS guest images and do not supply VPhoneOS's virtual kernel, boot contract, or asset-pack integration. See [Android GSI releases](https://developer.android.com/topic/generic-system-image/releases) and [GSI requirements](https://developer.android.com/topic/generic-system-image).
3. **Mixed mode is the documented 32-bit + 64-bit option** for Android 15/12/10/7 where shown. This is a vendor-defined guest configuration, not evidence that all applications or every host phone can run both ABIs.
4. The guide explicitly identifies Premium requirements. A third-party patch must not remove or bypass paid access, rewarded-ad requirements, or entitlement checks.
5. The official setup path documents importing Apps, Pictures, and Files into an existing guest. It does not document arbitrary external guest-ROM ZIP installation. The inspected `RomManager.extractRom` path registers VPhoneOS app assets and instance configuration rather than accepting a caller-selected ROM file; see [the native registration analysis](GUEST_IMAGE_REGISTRATION.md).

## Implementation direction

The highest-value, defensible patch target is currently limited to non-gating UI cleanup and compatibility diagnostics, and only after exact app-version fingerprints are verified. Do not add fake Android 16/17 entries, force Mixed mode, alter Premium gates, or claim custom-ROM import.

For a custom-ROM importer, the engine's image format and boot contract must first be independently established. A device-targeted LineageOS build cannot be assumed compatible with VPhoneOS virtual hardware.

## Older-version fallback

APKPure's version-history page lists VPhoneOS 4.13.2 (version code 5672, 2026-02-08) as an older arm64-v8a and armeabi-v7a XAPK variant. This is only a candidate research target, not a verified or tested build in this repository. Its published signing-certificate SHA-1 is `8e8d27607086d57cc0910771444fec9239fdbce6`. The 5.2.6 supplied artifact hashes are documented separately in `DEX_STATIC_FINDINGS.md`.

Source: [APKPure VPhoneOS 4.13.2 listing](https://apkpure.net/yoyo-snake-rush/com.yoyo.snake.rush/download/4.13.2). Third-party distribution metadata is treated as a lead only; validate package signature and payload before using an APK as a patch target.
