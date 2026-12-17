"""Build the small offline Japanese lookup from pinned MIT Exiled Exchange 2 matchers.

No icons, prices, descriptions, prompts or executable code are downloaded or embedded.
Run only when updating the dictionary. See THIRD_PARTY_NOTICES.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.request import urlopen

REV = "a8d66bf2208866e649863598dd3671c645184dd9"
URL = f"https://raw.githubusercontent.com/Kvan7/Exiled-Exchange-2/{REV}/renderer/public/data"
HASHES = {
    "ja-items": "cf9f75d2d3e3a8f39042ab15a3e5322e7a6270ca514577fa142a2bf409247bbf",
    "ja-stats": "4f05ebf9201dc073440fda5157b015193bcda08361d0bc54ce11c4e4a570446b",
    "en-stats": "a2011f540258c097c64e60d2203e4b80c15dc7199d631918fcbc6b155623a5d9",
}
OUTPUT = Path(__file__).resolve().parents[1] / "data" / "ja_equipment.json"


def rows(key, source):
    if source:
        data = (source / f"{key}.ndjson").read_bytes()
    else:
        with urlopen(f"{URL}/{key.replace('-', '/')}.ndjson", timeout=30) as response:
            data = response.read()
    if hashlib.sha256(data).hexdigest() != HASHES[key]:
        raise ValueError(f"Unexpected SHA256 for {key}")
    for line in data.decode("utf-8").splitlines():
        row = json.loads(line)
        yield from row.get("stats", [row])


def matchers(locale, source):
    for stat in rows(locale + "-stats", source):
        for m in stat.get("matchers", []):
            s = m["string"].strip()
            if m.get("advanced") or m.get("oils") or "\n" in s:
                continue
            # Match semantics, not the order in either language's arrays.
            key = stat["ref"], m.get("value"), bool(m.get("negate")), s.count("#")
            yield key, s


def unambiguous(pairs):
    return {k: next(iter(v)) for k, v in sorted(pairs.items()) if len(v) == 1}


def build(source):
    names, english, rules = defaultdict(set), defaultdict(set), defaultdict(set)
    for i in rows("ja-items", source):
        if i.get("namespace") not in ("ITEM", "UNIQUE") or not i.get("refName") or not i.get("name"):
            continue
        cat = i.get("craftable", {}).get("category")
        if i["namespace"] == "ITEM" and (not cat or i.get("w", 0) == 0 or cat in {
            "SoulCore", "Currency", "Omen", "QuestItem", "Map", "UncutSkillGem", "MapFragment",
            "MiscMapItem", "TowerAugment", "PinnacleKey", "VaultKey", "BrequelFruit", "AssassinCoin",
        }):
            continue
        names[i["name"]].add(i["refName"])
    for key, en in matchers("en", source):
        english[key].add(en)
    for key, jp in matchers("ja", source):
        candidates = english[key]
        if len(candidates) != 1:
            continue
        en = next(iter(candidates))
        jp = re.sub(r"\s+", "", jp)
        # Only translate multiple independent rolls when the order is known.
        if key[-1] > 1 and not (key[-1] == 2 and "#から#" in jp and "# to #" in en):
            continue
        if sorted(re.findall(r"\d+", jp)) != sorted(re.findall(r"\d+", en)):
            continue
        if jp and jp != en:
            rules[jp].add(en)
    return {"names": unambiguous(names), "mods": unambiguous(rules)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, help="local directory with ja-items.ndjson, ja-stats.ndjson, en-stats.ndjson")
    args = parser.parse_args()
    output = build(args.source)
    OUTPUT.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print({key: len(value) for key, value in output.items()})
