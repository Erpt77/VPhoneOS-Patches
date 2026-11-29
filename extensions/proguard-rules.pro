# Shared R8 rules for extension DEX files.
-dontobfuscate
-dontoptimize
-keepattributes *

# Extension classes are invoked by bytecode injected by patches.
-keep class !kotlin.**,!kotlinx.**,** {
    *;
}
