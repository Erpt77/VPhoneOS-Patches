#!/usr/bin/env python3
"""Verify the narrow VPhoneOS 5.2.6 soft-promotion patch fingerprint.

This is a static compatibility check, not a substitute for applying the MPP
and running VPhoneOS on a device.
"""
from __future__ import annotations
import argparse
import json
import struct
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

TARGET_CLASS = "Lcom/vphonegaga/titan/module/ads/AdsModule$AdsXmlData;"
TARGET_NAME = "getSoftAdsRuleInfoArrayOrDefault"
FILTER_CLASS = "Lcom/common/utils/LocalUtils;"
FILTER_NAME = "localeLanguageIsZh"
PROMO_IDS = (9, 11, 14)
DISPLAY_AD_TARGETS = (
    ("Lcom/vphonegaga/titan/ads/ADHelper;", "showLauncherAd", ("Landroid/app/Activity;",),
     "Lcom/vphonegaga/titan/ads/MobileAdsHelper;->showInterstitialAd(Landroid/app/Activity;Ljava/lang/String;)V"),
    ("Lcom/vphonegaga/titan/ads/ADHelper;", "showSplashAd", ("Landroid/app/Activity;", "Landroid/view/ViewGroup;"),
     "Lcom/vphonegaga/titan/ads/MobileAdsHelper;->showInterstitialAd(Landroid/app/Activity;Ljava/lang/String;)V"),
    ("Lcom/vphonegaga/titan/ads/ADHelper;", "showStartAd", ("Landroid/app/Activity;", "Landroid/view/ViewGroup;"),
     "Lcom/vphonegaga/titan/ads/MobileAdsHelper;->showSplashAd(Landroid/app/Activity;Landroid/view/ViewGroup;Ljava/lang/String;)V"),
)


def uleb(data: bytes, pos: int) -> tuple[int, int]:
    value = shift = 0
    while True:
        byte = data[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if byte < 0x80:
            return value, pos
        shift += 7
        if shift > 35:
            raise ValueError("invalid ULEB128")


def read_string(data: bytes, off: int) -> str:
    _, pos = uleb(data, off)
    end = data.index(b"\0", pos)
    return data[pos:end].decode("utf-8", "replace")


class DexFile:
    def __init__(self, data: bytes, name: str):
        if data[:4] != b"dex\n":
            raise ValueError(f"{name}: not a DEX file")
        self.data, self.name = data, name
        h = struct.unpack_from("<20I", data, 0x20)
        string_n, string_off = h[6], h[7]
        type_n, type_off = h[8], h[9]
        proto_n, proto_off = h[10], h[11]
        method_n, method_off = h[14], h[15]
        class_n, class_off = h[16], h[17]
        self.strings = [read_string(data, struct.unpack_from("<I", data, string_off + 4*i)[0]) for i in range(string_n)]
        self.types = [self.strings[struct.unpack_from("<I", data, type_off + 4*i)[0]] for i in range(type_n)]
        self.protos = []
        for i in range(proto_n):
            _, ret_idx, params_off = struct.unpack_from("<III", data, proto_off + 12*i)
            params = []
            if params_off:
                count = struct.unpack_from("<I", data, params_off)[0]
                params = [self.types[struct.unpack_from("<H", data, params_off + 4 + 2*j)[0]] for j in range(count)]
            self.protos.append((self.types[ret_idx], tuple(params)))
        self.methods = []
        for i in range(method_n):
            class_idx, proto_idx, name_idx = struct.unpack_from("<HHI", data, method_off + 8*i)
            ret, params = self.protos[proto_idx]
            self.methods.append((self.types[class_idx], self.strings[name_idx], params, ret))
        self.definitions = []
        for i in range(class_n):
            values = struct.unpack_from("<8I", data, class_off + 32*i)
            class_idx, _, _, _, _, _, class_data_off, _ = values
            if not class_data_off:
                continue
            class_desc = self.types[class_idx]
            pos = class_data_off
            static_fields, pos = uleb(data, pos)
            instance_fields, pos = uleb(data, pos)
            direct_methods, pos = uleb(data, pos)
            virtual_methods, pos = uleb(data, pos)
            for _ in range(static_fields + instance_fields):
                _, pos = uleb(data, pos)
                _, pos = uleb(data, pos)
            for kind, count in (("direct", direct_methods), ("virtual", virtual_methods)):
                method_idx = 0
                for _ in range(count):
                    diff, pos = uleb(data, pos)
                    method_idx += diff
                    access_flags, pos = uleb(data, pos)
                    code_off, pos = uleb(data, pos)
                    self.definitions.append((class_desc, method_idx, access_flags, code_off, kind))

    @staticmethod
    def instruction_widths() -> list[int]:
        w = [1] * 256
        two = [0x02,0x05,0x08,0x13,0x15,0x16,0x19,0x1a,0x1c,0x1f,0x20,0x22,0x23,0x29]
        two += list(range(0x2d,0x3e)) + list(range(0x44,0x6e))
        two += list(range(0x6e,0x73)) + list(range(0x74,0x79))
        two += list(range(0x90,0xb0)) + list(range(0xd0,0xe3)) + [0xfc,0xfe,0xff]
        for op in two: w[op] = 2
        three = [0x03,0x06,0x09,0x14,0x17,0x1b,0x24,0x25,0x26,0x2a,0x2b,0x2c]
        three += list(range(0x6e,0x73)) + list(range(0x74,0x79)) + [0xfc,0xfd]
        for op in three: w[op] = 3
        w[0x18] = 5
        w[0xfa] = w[0xfb] = 4
        return w

    def code_info(self, code_off: int):
        regs, ins, _, _, _, size = struct.unpack_from("<HHHHII", self.data, code_off)
        units = struct.unpack_from(f"<{size}H", self.data, code_off + 16) if size else ()
        return regs, ins, units

    def instructions(self, units):
        widths = self.instruction_widths()
        i = 0
        while i < len(units):
            first = units[i]
            op = first & 0xff
            if op == 0 and first in (0x0100, 0x0200, 0x0300):
                if i + 1 >= len(units): break
                if first == 0x0100:
                    width = 4 + units[i+1] * 2
                elif first == 0x0200:
                    width = 2 + units[i+1] * 4
                else:
                    if i + 3 >= len(units): break
                    element_width = units[i+1]
                    count = units[i+2] | (units[i+3] << 16)
                    width = 4 + (element_width * count + 1) // 2
            else:
                width = widths[op]
            if i + width > len(units): break
            yield i, op, units[i:i+width]
            i += max(width, 1)

    def method_descriptor(self, idx: int) -> str:
        cls, name, params, ret = self.methods[idx]
        return f"{cls}->{name}({''.join(params)}){ret}"


def verify(apks_path: Path) -> dict:
    with zipfile.ZipFile(apks_path) as apks:
        meta_name = "meta.sai_v2.json" if "meta.sai_v2.json" in apks.namelist() else "meta.sai_v1.json"
        meta = json.loads(apks.read(meta_name))
        if (meta.get("package"), meta.get("version_name"), meta.get("version_code")) != ("com.yoyo.snake.rush", "5.2.6", 6956):
            raise ValueError("APKS metadata does not match VPhoneOS 5.2.6 (com.yoyo.snake.rush, code 6956)")
        if "base.apk" not in apks.namelist():
            raise ValueError("APKS container is missing base.apk")
        base = zipfile.ZipFile(__import__("io").BytesIO(apks.read("base.apk")))
        if "assets/ads/ads.xml" not in base.namelist():
            raise ValueError("Base APK is missing assets/ads/ads.xml")
        ads_root = ET.fromstring(base.read("assets/ads/ads.xml"))
        promo_titles_by_channel = {}
        app_market_rule_seen = False
        for channel in ads_root.findall("channel"):
            channel_id = channel.get("id", "")
            channel_key = channel_id + (":" + channel.get("language") if channel.get("language") else "")
            rules = [node for soft in channel.findall("soft") for node in list(soft)]
            by_id = {rule.get("id"): rule for rule in rules}
            if "9" not in by_id or by_id["9"].get("apk_name") != "mark.via":
                raise ValueError(f"Expected VIA promotional rule 9 for channel {channel_key}")
            if "11" in by_id:
                if by_id["11"].get("apk_name") != "com.vphonegaga.appmarket":
                    raise ValueError(f"Unexpected app-market rule 11 for channel {channel_key}")
                app_market_rule_seen = True
            vip_rule = by_id.get("14")
            if vip_rule is None or vip_rule.get("apk_name") != "com.vphonegaga.tian":
                raise ValueError(f"Expected membership/profile rule 14 for channel {channel_key}")
            promo_titles_by_channel[channel_key] = vip_rule.get("title", "")
        if not app_market_rule_seen:
            raise ValueError("No app-market promotion rule 11 found in any channel")
        if not any(title in ("VIP", "会员") for title in promo_titles_by_channel.values()):
            raise ValueError("No VIP/membership title found for conditional ID 14 filtering")
        if not any(title == "我的" for title in promo_titles_by_channel.values()):
            raise ValueError("No profile-title variant found; verify ID 14 is preserved on alternate channels")
        dex_entries = sorted(n for n in base.namelist() if n.endswith(".dex"))
        if len(dex_entries) != 9:
            raise ValueError(f"Expected nine base DEX files; found {len(dex_entries)}")
        definitions = []
        all_dexes = []
        for dex_name in dex_entries:
            dex = DexFile(base.read(dex_name), dex_name)
            all_dexes.append(dex)
            for class_desc, method_idx, flags, code_off, kind in dex.definitions:
                desc = dex.method_descriptor(method_idx)
                if class_desc == TARGET_CLASS and desc.startswith(f"{TARGET_CLASS}->{TARGET_NAME}("):
                    definitions.append((dex_name, dex, method_idx, flags, code_off, desc))
        if len(definitions) != 1:
            raise ValueError(f"Expected exactly one defined target method; found {len(definitions)}")
        dex_name, dex, method_idx, flags, code_off, desc = definitions[0]
        expected = f"{TARGET_CLASS}->{TARGET_NAME}()Landroid/util/SparseArray;"
        if desc != expected:
            raise ValueError(f"Unexpected target descriptor: {desc}")
        if not code_off:
            raise ValueError("Target method has no DEX code")
        regs, ins, units = dex.code_info(code_off)
        if (regs, ins) != (3, 1):
            raise ValueError(f"Unexpected register layout: registers={regs}, ins={ins}")
        calls, returns = [], []
        for offset, op, inst in dex.instructions(units):
            if op in (*range(0x6e,0x73), *range(0x74,0x79)):
                called = dex.method_descriptor(inst[1])
                if called == f"{FILTER_CLASS}->{FILTER_NAME}()Z":
                    calls.append(offset)
            if op == 0x11:
                returns.append((offset, (inst[0] >> 8) & 0xff))
        if len(calls) != 1:
            raise ValueError(f"Fingerprint call filter expected once; found {len(calls)}")
        if len(returns) != 3:
            raise ValueError(f"Expected three return-object paths; found {len(returns)}")
        if any(reg != 2 for _, reg in returns):
            raise ValueError(f"Unexpected return register(s): {returns}")

        display_ad_results = []
        for class_desc, name, params, expected_call in DISPLAY_AD_TARGETS:
            expected_desc = f"{class_desc}->{name}({''.join(params)})V"
            matches = []
            for candidate_dex in all_dexes:
                for defined_class, defined_idx, _, defined_code, _ in candidate_dex.definitions:
                    if defined_class == class_desc and candidate_dex.method_descriptor(defined_idx) == expected_desc:
                        matches.append((candidate_dex, defined_code))
            if len(matches) != 1 or not matches[0][1]:
                raise ValueError(f"Expected exactly one coded display method {expected_desc}; found {len(matches)}")
            candidate_dex, candidate_code = matches[0]
            _, _, candidate_units = candidate_dex.code_info(candidate_code)
            found_calls = []
            for offset, op, inst in candidate_dex.instructions(candidate_units):
                if op in (*range(0x6e,0x73), *range(0x74,0x79)):
                    if candidate_dex.method_descriptor(inst[1]) == expected_call:
                        found_calls.append(offset)
            if len(found_calls) != 1:
                raise ValueError(f"Expected one display-only ad SDK call in {expected_desc}; found {len(found_calls)}")
            display_ad_results.append({"method": expected_desc, "sdk_display_call_offsets": found_calls})

        return {
            "package": meta["package"],
            "version": meta["version_name"],
            "version_code": meta["version_code"],
            "dex_count": len(dex_entries),
            "target_dex": dex_name,
            "target_method": desc,
            "fingerprint_call_offsets_code_units": calls,
            "return_object_paths_code_units_and_registers": returns,
            "registers_size": regs,
            "ins_size": ins,
            "filtered_soft_promotion_ids": list(PROMO_IDS),
            "id_14_titles_by_channel": promo_titles_by_channel,
            "id_14_filter_rule": "remove only when title is exactly VIP or 会员; preserve 我的 profile shortcut",
            "preserved_shortcut_ids": [10, 12, 13, 15, 16],
            "non_rewarded_display_methods": display_ad_results,
            "rewarded_callback_path": "HomePageActivity / TTADHelper / IAdCallback is not a patch target",
            "status": "PASS (static fingerprint, register-layout, bundled ad-rule, and display-method checks only)",
        }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("apks", type=Path, help="VPhoneOS split APK backup (.apks)")
    args = parser.parse_args()
    print(json.dumps(verify(args.apks), indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
