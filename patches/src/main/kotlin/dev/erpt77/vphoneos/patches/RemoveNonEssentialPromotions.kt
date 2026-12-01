package dev.erpt77.vphoneos.patches

import app.morphe.patcher.Fingerprint
import app.morphe.patcher.extensions.InstructionExtensions.addInstructions
import app.morphe.patcher.methodCall
import app.morphe.patcher.patch.AppTarget
import app.morphe.patcher.patch.ApkFileType
import app.morphe.patcher.patch.Compatibility
import app.morphe.patcher.patch.patch

/**
 * Identifies the app's soft-promotion loader, not the rewarded-ad or purchase
 * entitlement paths. The method is only matched when it still requests the
 * VPhoneOS soft-ad data feed.
 */
private object SoftPromotionFeedFingerprint : Fingerprint(
    definingClass = "Lcom/vphonegaga/titan/module/ads/AdsModule;",
    name = "startWork",
    isStatic = false,
    returnType = "V",
    parameters = emptyList(),
    filters = listOf(
        methodCall(
            definingClass = "Lcom/vphonegaga/titan/VPhoneInstance;",
            name = "requestAdsData",
            parameters = listOf("Lcom/vphonegaga/titan/module/ads/IAdsDataCallback;"),
            returnType = "V"
        )
    )
)

@Suppress("unused")
val removeNonEssentialPromotions = patch(
    name = "Remove non-essential promotions",
    description = "Hides VPhoneOS soft promotional cards and stops their remote promo feed. Rewarded ads, VIP, purchases, and access requirements are not changed.",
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
        // This method only starts the soft-promotion data request and its async
        // ads.xml refresh. Returning here leaves guest start/stop, VIP checks,
        // rewarded-ad helpers, and purchase flows untouched.
        SoftPromotionFeedFingerprint.method.addInstructions(
            0,
            "return-void"
        )
    }
}
