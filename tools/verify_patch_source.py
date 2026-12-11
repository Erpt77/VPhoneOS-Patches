#!/usr/bin/env python3
"""Guard the patch source against broad or entitlement-related changes."""
from pathlib import Path
import re
import sys

SOURCE = Path("patches/src/main/kotlin/dev/erpt77/vphoneos/patches/RemoveNonEssentialPromotions.kt")
text = SOURCE.read_text(encoding="utf-8")

required = [
    'packageName = "com.yoyo.snake.rush"',
    'version = "5.2.6"',
    "versionCode = 6956",
    "SoftPromotionRulesFingerprint",
    "LauncherAdDisplayFingerprint",
    "SplashAdDisplayFingerprint",
    "StartAdDisplayFingerprint",
    "method.addInstructionsWithLabels(index, filterPromotions)",
    'const/16 v1, 0x9',
    'const/16 v1, 0xb',
    'const/16 v1, 0xe',
    'TextUtils;->equals(Ljava/lang/CharSequence;Ljava/lang/CharSequence;)Z',
    'const-string v1, "VIP"',
    'const-string v1, "会员"',
    'import app.morphe.patcher.patch.resourceFile',
    'private fun removePromoRules(',
    'resourceFile("assets/ads/ads.xml")',
    'resourceFile("assets/show_ads_application_list.xml")',
    'rule.getAttribute("packages").split',
    'rule.getAttribute("title") in setOf("VIP", "会员")',
    'setFeature("http://apache.org/xml/features/disallow-doctype-decl", true)',
]
missing = [item for item in required if item not in text]
if missing:
    print("FAIL: missing required source invariant(s):", *missing, sep="\n- ", file=sys.stderr)
    sys.exit(1)

if text.count('method.addInstructions(0, "return-void")') != 3:
    raise SystemExit("FAIL: expected exactly three display-only return-void edits")

for forbidden in (
    "RomVersionReqManager",
    "isStartAllowed",
    "popVipRequiredDialog",
    "loginTestVip",
    "IAdCallback;",
    "onAdLoadResult",
    "onAdClosed",
    "HomePageActivity",
    "setVip",
    "isVip",
):
    if re.search(rf'(?m)^\s*(?:definingClass|name)\s*=\s*".*{re.escape(forbidden)}', text):
        raise SystemExit(f"FAIL: patch fingerprint unexpectedly targets {forbidden}")

print("PASS: version pin, four narrow fingerprints, bundled promo XML filters, safe XML parser settings, conditional VIP-label handling, and three display-only ad suppressions")
print("NOTE: runtime and rewarded-ad behavior still require on-device testing")
