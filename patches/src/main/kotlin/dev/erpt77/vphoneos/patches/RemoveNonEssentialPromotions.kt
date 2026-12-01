package dev.erpt77.vphoneos.patches

import app.morphe.patcher.Fingerprint
import app.morphe.patcher.extensions.InstructionExtensions.addInstructions
import app.morphe.patcher.methodCall
import app.morphe.patcher.patch.AppTarget
import app.morphe.patcher.patch.ApkFileType
import app.morphe.patcher.patch.Compatibility
import app.morphe.patcher.patch.patch

/**
 * Matches the final soft-promotion rule selection method. The rule list is
 * separate from rewarded-ad and purchase-entitlement logic.
 */
private object SoftPromotionRulesFingerprint : Fingerprint(
    definingClass = "Lcom/vphonegaga/titan/module/ads/AdsModule\$AdsXmlData;",
    name = "getSoftAdsRuleInfoArrayOrDefault",
    isStatic = false,
    returnType = "Landroid/util/SparseArray;",
    parameters = emptyList(),
    filters = listOf(
        methodCall(
            definingClass = "Lcom/common/utils/LocalUtils;",
            name = "localeLanguageIsZh",
            parameters = emptyList(),
            returnType = "Z"
        )
    )
)

@Suppress("unused")
val removeNonEssentialPromotions = patch(
    name = "Remove non-essential promotions",
    description = "Hides the VIP upsell, VIA browser promotion, and app-market promotion tiles. Settings, import/export, camera, Play Store, help, rewarded ads, VIP entitlements, and purchases remain untouched.",
    default = true
) {
    compatibleWith(
        Compatibility(
            name = "VPhoneOS",
            packageName = "com.yoyo.snake.rush",
            apkFileType = ApkFileType.APKS,
            appIconColor = 0x3D506A,
            targets = listOf(
                AppTarget(
                    version = "5.2.6",
                    versionCode = 6956
                )
            )
        )
    )

    execute {
        val method = SoftPromotionRulesFingerprint.method
        val returnObjectIndices = method.implementation!!.instructions
            .mapIndexedNotNull { index, instruction ->
                index.takeIf { instruction.opcode.name == "RETURN_OBJECT" }
            }

        if (returnObjectIndices.size != 3) {
            throw IllegalStateException(
                "Unexpected VPhoneOS soft-promotion rule method layout: " +
                    "expected 3 return-object paths, found ${returnObjectIndices.size}"
            )
        }

        // v0 contains the selected SparseArray and v1 is a free local register
        // in the verified 5.2.6 method (registers_size=3, ins_size=1).
        // Remove only promotional rule IDs. Core shortcuts are retained.
        val filterPromotions = """
            const/16 v1, 0x9
            invoke-virtual {v0, v1}, Landroid/util/SparseArray;->remove(I)V
            const/16 v1, 0xb
            invoke-virtual {v0, v1}, Landroid/util/SparseArray;->remove(I)V
            const/16 v1, 0xe
            invoke-virtual {v0, v1}, Landroid/util/SparseArray;->remove(I)V
        """.trimIndent()

        returnObjectIndices.asReversed().forEach { index ->
            method.addInstructions(index, filterPromotions)
        }
    }
}
