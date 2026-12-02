# Testing and verification

## Static APK verifier

The project does not commit proprietary VPhoneOS APKs. Run the verifier against the exact split backup you own:

\`\`\`bash
python3 tools/verify_vphoneos_apks.py /path/to/VPhoneOS_com,yoyo,snake,rush_5,2,6.apks
\`\`\`

The verifier checks:

- Package \`com.yoyo.snake.rush\`, version \`5.2.6\`, version code \`6956\`.
- Nine DEX files in the base APK.
- Exactly one definition of \`AdsModule$AdsXmlData.getSoftAdsRuleInfoArrayOrDefault()SparseArray\`.
- Exactly one locale-helper call used by the Morphe fingerprint.
- Three return-object paths, all in register \`v2\`, with the expected three-register / one-input method layout.
- The bundled ad XML's VIA and app-market promotion IDs.
- The separate show_ads_application_list.xml VIA rule.
- The channel-specific ID 14 labels: remove only \`VIP\` / \`会员\`; preserve \`我的\` profile entries.
- Exactly one expected SDK display call in each of the three launch/splash display methods.

The verifier's PASS result is static evidence only. It does not apply the MPP or run VPhoneOS.

## Patch source invariant check

Run:

\`\`\`bash
python3 tools/verify_patch_source.py
\`\`\`

GitHub Actions runs this check and Python syntax compilation before the Morphe build. It guards the version pin, expected fingerprints, selected rule IDs, conditional VIP-label check, bundled XML resource edits, secure XML parser settings, fail-closed asset matching, and three display-only no-op edits. It also checks that the patch source does not target the known guest-start, VIP, or ad-callback gate methods.

## Read-only ROM preflight inspector

The external-ROM investigation includes a read-only archive inspector. Run it with:

    python3 tools/inspect_android_rom.py /path/to/rom.zip
    python3 tools/inspect_android_rom.py /path/to/rom.zip --json

Its unit tests run in CI. The inspector checks archive paths, candidate partition filenames, sparse-image headers, boot-image magic, and selected filesystem signatures. It does not extract or install images and cannot prove VPhoneOS compatibility.

## Morphe build

The reproducible build command is:

\`\`\`bash
./gradlew --no-daemon buildAndroid
\`\`\`

GitHub Actions uses the checked-in Gradle wrapper and uploads the generated MPP plus diagnostics. The final patch build passed in [run #46570962276](https://github.com/Erpt77/VPhoneOS-Patches/actions/runs/46570962276); source invariants passed in [run #46571023246](https://github.com/Erpt77/VPhoneOS-Patches/actions/runs/46571023246). A successful build validates compilation and packaging, not runtime behavior.

The generated MPP SHA-256 is `ac3c1cf9843544e7ca4bd61f4730d7ab2078c21daee7a5e65df3ee88b9779ed7`.

## Runtime verification still required

No Android emulator or connected Android device is available in the build workspace. Before calling this a stable release, apply the MPP to a disposable VPhoneOS 5.2.6 installation and verify:

1. The app launches and reaches the normal start screen.
2. A guest can be created, started, stopped, and reopened.
3. VIA browser and app-market promotional tiles are absent.
4. The VIP upsell tile is absent on official channels, while the \`我的\` profile entry remains on alternate channels.
5. Launch/splash/interstitial displays targeted by the patch no longer appear.
6. Settings, Import&Export, Camera, Play Store, and Help shortcuts still work.
7. The separate callback-driven full-screen ad path and all VIP/purchase/guest-access requirements remain unchanged.
8. Existing guest data remains intact and rollback to the unpatched app works.

Do not test on the only copy of a virtual machine or its data. No Android 16/17 guest image or external-ROM importer is included in this patch. The ROM preflight utility is not an importer.
