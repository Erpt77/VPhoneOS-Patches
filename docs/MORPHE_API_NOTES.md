# Morphe patch API and VPhoneOS patch targets

## Official patch structure

The repository's Gradle configuration follows the Morphe patches template conventions. Morphe patches are Kotlin declarations built into an `.mpp` bundle using the template's `buildAndroid` task.

The documented bytecode-patch shape is:

```kotlin
val examplePatch = bytecodePatch(
    name = "Descriptive patch name",
    description = "Describes the behavior changed by this patch.",
    default = false
) {
    compatibleWith(
        Compatibility(
            name = "VPhoneOS",
            packageName = "com.yoyo.snake.rush",
            targets = listOf(AppTarget(version = "5.2.6"))
        )
    )

    execute {
        // Only add a Fingerprint and bytecode edit after the exact method
        // body, parameters, registers, and semantics have been verified.
    }
}
```

This is a structural example, not a functional patch. No patch source is committed yet because the target methods have not been decompiled and validated.

## Fingerprinting API

Morphe fingerprints are partial descriptions of methods. They can constrain the defining class, method name, return type, parameter descriptors, static/instance status, access flags, and instruction filters such as string constants, method calls, field accesses, literals, and opcodes. A fingerprint should uniquely identify the intended method and fail when no match exists.

For this target, the initial candidate declarations are:

| DEX method | Descriptor | Current assessment |
|---|---|---|
| `RomVersionReqManager.isStartAllowed` | `(I)Z` | App-side candidate; body still needs inspection |
| `RomManager.checkIs64bit` | `(Ljava/lang/String;)I` | Native method; no DEX implementation body |
| `RomManager.checkBackupFileIs64bit` | `(Ljava/lang/String;Ljava/lang/String;I)I` | Native method; no DEX implementation body |
| `SettingRomActivity.popSelectRomDialog` | To be resolved | UI candidate; exact signature/body not yet inspected |
| `VPhoneManager.startInstance` | To be resolved | Guest-start path; overloads and call flow need inspection |

Do not fingerprint only by method name. Confirm exact descriptors and stable instructions, then test uniqueness against the complete target APK. Pin the initial patch to package `com.yoyo.snake.rush` and version `5.2.6`; unknown versions must not receive edits.

## Native boundary discovered in VPhoneOS 5.2.6

The valid ARM64 APK split includes:

- `libuserkernel.so`: ELF32 / ARM
- `libuserkernel64.so`: ELF64 / AArch64
- `libtranslator_x32.so`, `libtranslator_x32_fex.so`
- `libtranslator_x64.so`, `libtranslator_x64_fex.so`
- `libloader32.so`, `libloader64.so`

The exported JNI table in `libVPhoneGaGaLib.so` includes `VPhoneGaGaLibHelper.is32BitSupported`, `is64Bit`, and `is64BitSupported`, plus native `RomManager.checkIs64bit` and `checkBackupFileIs64bit`.

This is evidence of both 32-bit and 64-bit execution components in the VPhoneOS 5.2.6 host package. It is not evidence that every guest OS image supports both ABIs. The engine's per-image capability logic and guest metadata must be traced.

Because the ABI checks and core ROM operations are native, a Kotlin/DEX patch cannot create missing native engine support. A DEX patch could only change app-side UI or call-site behavior, and only if the target logic is safe and fully understood. No artificial Android 16/17 entries or forced capability flags will be added.

## Current build gap

The Morphe plugin, version catalog, patch module build script, and extension R8 rules are committed on `dev`. The Gradle wrapper launcher/JAR and actual Kotlin patch source have not yet been added, so the repository has not been built and no `.mpp` exists.

## References

- [Morphe patches template](https://github.com/MorpheApp/morphe-patches-template)
- [Morphe patch anatomy](https://github.com/MorpheApp/morphe-patcher/blob/main/docs/2_2_patch_anatomy.md)
- [Morphe fingerprinting](https://github.com/MorpheApp/morphe-patcher/blob/main/docs/2_2_1_fingerprinting.md)
- [Morphe project structure and conventions](https://github.com/MorpheApp/morphe-patcher/blob/main/docs/3_structure_and_conventions.md)
