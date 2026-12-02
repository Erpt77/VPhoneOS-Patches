package dev.erpt77.vphoneos.patches

import app.morphe.patcher.Fingerprint
import app.morphe.patcher.extensions.InstructionExtensions.addInstructions
import app.morphe.patcher.extensions.InstructionExtensions.addInstructionsWithLabels
import app.morphe.patcher.methodCall
import app.morphe.patcher.patch.AppTarget
import app.morphe.patcher.patch.ApkFileType
import app.morphe.patcher.patch.Compatibility
import app.morphe.patcher.patch.patch
import app.morphe.patcher.patch.resourceFile
import com.android.tools.smali.dexlib2.iface.instruction.OneRegisterInstruction
import org.w3c.dom.Element
import java.io.StringReader
import java.io.StringWriter
import javax.xml.XMLConstants
import javax.xml.parsers.DocumentBuilderFactory
import javax.xml.transform.OutputKeys
import javax.xml.transform.TransformerFactory
import javax.xml.transform.dom.DOMSource
import javax.xml.transform.stream.StreamResult
import org.xml.sax.InputSource

/**
 * Removes only known non-essential promotional entries from a bundled XML file.
 * Entitlement, rewarded-ad and required app flows are not represented here.
 */
private fun removePromoRules(
    xml: String,
    containerTag: String,
    shouldRemove: (Element) -> Boolean
): String {
    val factory = DocumentBuilderFactory.newInstance().apply {
        setFeature("http://apache.org/xml/features/disallow-doctype-decl", true)
        setFeature("http://xml.org/sax/features/external-general-entities", false)
        setFeature("http://xml.org/sax/features/external-parameter-entities", false)
        setAttribute(XMLConstants.ACCESS_EXTERNAL_DTD, "")
        setAttribute(XMLConstants.ACCESS_EXTERNAL_SCHEMA, "")
        isXIncludeAware = false
        isExpandEntityReferences = false
    }
    val document = factory.newDocumentBuilder().parse(InputSource(StringReader(xml)))
    val containers = document.getElementsByTagName(containerTag)
    var removedCount = 0

    for (containerIndex in 0 until containers.length) {
        val container = containers.item(containerIndex) as? Element ?: continue
        for (childIndex in container.childNodes.length - 1 downTo 0) {
            val child = container.childNodes.item(childIndex) as? Element ?: continue
            if ((child.tagName == "rule" || child.tagName == "rule_ex") && shouldRemove(child)) {
                container.removeChild(child)
                removedCount++
            }
        }
    }

    check(removedCount > 0) { "No matching promotional rules found in $containerTag; refusing a silent no-op" }

    val transformerFactory = TransformerFactory.newInstance().apply {
        setAttribute(XMLConstants.ACCESS_EXTERNAL_DTD, "")
        setAttribute(XMLConstants.ACCESS_EXTERNAL_STYLESHEET, "")
    }
    val transformer = transformerFactory.newTransformer().apply {
        setOutputProperty(OutputKeys.ENCODING, "UTF-8")
        setOutputProperty(OutputKeys.OMIT_XML_DECLARATION, "no")
        setOutputProperty(OutputKeys.INDENT, "yes")
    }
    return StringWriter().also { writer ->
        transformer.transform(DOMSource(document), StreamResult(writer))
    }.toString()
}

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

/**
 * These three methods only display launch/splash/interstitial placements.
 * Their call sites do not wait for an ad-close callback before continuing.
 */
private object LauncherAdDisplayFingerprint : Fingerprint(
    definingClass = "Lcom/vphonegaga/titan/ads/ADHelper;",
    name = "showLauncherAd",
    isStatic = false,
    returnType = "V",
    parameters = listOf("Landroid/app/Activity;"),
    filters = listOf(
        methodCall(
            definingClass = "Lcom/vphonegaga/titan/ads/MobileAdsHelper;",
            name = "showInterstitialAd",
            parameters = listOf("Landroid/app/Activity;", "Ljava/lang/String;"),
            returnType = "V"
        )
    )
)

private object SplashAdDisplayFingerprint : Fingerprint(
    definingClass = "Lcom/vphonegaga/titan/ads/ADHelper;",
    name = "showSplashAd",
    isStatic = false,
    returnType = "V",
    parameters = listOf("Landroid/app/Activity;", "Landroid/view/ViewGroup;"),
    filters = listOf(
        methodCall(
            definingClass = "Lcom/vphonegaga/titan/ads/MobileAdsHelper;",
            name = "showInterstitialAd",
            parameters = listOf("Landroid/app/Activity;", "Ljava/lang/String;"),
            returnType = "V"
        )
    )
)

private object StartAdDisplayFingerprint : Fingerprint(
    definingClass = "Lcom/vphonegaga/titan/ads/ADHelper;",
    name = "showStartAd",
    isStatic = false,
    returnType = "V",
    parameters = listOf("Landroid/app/Activity;", "Landroid/view/ViewGroup;"),
    filters = listOf(
        methodCall(
            definingClass = "Lcom/vphonegaga/titan/ads/MobileAdsHelper;",
            name = "showSplashAd",
            parameters = listOf(
                "Landroid/app/Activity;",
                "Landroid/view/ViewGroup;",
                "Ljava/lang/String;"
            ),
            returnType = "V"
        )
    )
)

@Suppress("unused")
val removeNonEssentialPromotions = patch(
    name = "Remove non-essential promotions",
    description = "Removes known third-party promo tiles and non-rewarded launch/splash ad displays. Rewarded-ad callbacks, account/profile, settings, import/export, camera, Play Store, help, VIP entitlements, and purchases remain untouched.",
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
        // Clean the bundled fallback promotion catalogue. The title check is
        // channel-aware: ID 14 is an account/profile shortcut on some channels.
        val adsXml = resourceFile("assets/ads/ads.xml")
        adsXml.writeText(
            removePromoRules(adsXml.readText(), "soft") { rule ->
                val id = rule.getAttribute("id")
                id == "9" || id == "11" ||
                    (id == "14" && rule.getAttribute("title") in setOf("VIP", "会员"))
            }
        )

        // The separate application-promotion list contains only the VIA entry.
        val appAdsXml = resourceFile("assets/show_ads_application_list.xml")
        appAdsXml.writeText(
            removePromoRules(appAdsXml.readText(), "list") { rule ->
                rule.getAttribute("packages").split(',').any { it.trim() == "mark.via" }
            }
        )

        val method = SoftPromotionRulesFingerprint.method
        val returnObjectPaths = method.implementation!!.instructions
            .mapIndexedNotNull { index, instruction ->
                if (instruction.opcode.name != "RETURN_OBJECT") {
                    null
                } else {
                    index to (instruction as OneRegisterInstruction).registerA
                }
            }

        if (returnObjectPaths.size != 3 || returnObjectPaths.any { it.second != 2 }) {
            throw IllegalStateException(
                "Unexpected VPhoneOS soft-promotion rule method layout: " +
                    "expected three return-object paths in v2"
            )
        }

        // registers_size=3 and ins_size=1 in the verified 5.2.6 target:
        // v2 holds the returned SparseArray; v0/v1 are temporary registers.
        // IDs 9 and 11 are consistently VIA and app-market promotions.
        // ID 14 is removed only when its title is VIP/会员; on other store
        // channels it is the user's profile entry ("我的") and is preserved.
        returnObjectPaths.asReversed().forEach { (index, arrayRegister) ->
            val label = index.toString()
            val filterPromotions = """
                const/16 v1, 0x9
                invoke-virtual {v$arrayRegister, v1}, Landroid/util/SparseArray;->remove(I)V
                const/16 v1, 0xb
                invoke-virtual {v$arrayRegister, v1}, Landroid/util/SparseArray;->remove(I)V

                const/16 v1, 0xe
                invoke-virtual {v$arrayRegister, v1}, Landroid/util/SparseArray;->get(I)Ljava/lang/Object;
                move-result-object v0
                check-cast v0, Lcom/vphonegaga/titan/module/ads/SoftAdsRuleInfo;
                if-eqz v0, :after_vip_$label
                invoke-virtual {v0}, Lcom/vphonegaga/titan/module/ads/SoftAdsRuleInfo;->getTitle()Ljava/lang/String;
                move-result-object v0
                const-string v1, "VIP"
                invoke-static {v0, v1}, Landroid/text/TextUtils;->equals(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Z
                move-result v1
                if-nez v1, :remove_vip_$label
                const-string v1, "会员"
                invoke-static {v0, v1}, Landroid/text/TextUtils;->equals(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Z
                move-result v1
                if-eqz v1, :after_vip_$label
                :remove_vip_$label
                const/16 v1, 0xe
                invoke-virtual {v$arrayRegister, v1}, Landroid/util/SparseArray;->remove(I)V
                :after_vip_$label
            """.trimIndent()
            method.addInstructionsWithLabels(index, filterPromotions)
        }

        // These are fire-and-forget presentation methods. Their callers
        // continue independently; rewarded callback paths are not modified.
        LauncherAdDisplayFingerprint.method.addInstructions(0, "return-void")
        SplashAdDisplayFingerprint.method.addInstructions(0, "return-void")
        StartAdDisplayFingerprint.method.addInstructions(0, "return-void")
    }
}
