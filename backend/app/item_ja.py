"""Local, deterministic Japanese clipboard adapter. Never send a paste to a translator."""
from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from pathlib import Path

HEADER = re.compile(r"(?m)^[ \t\ufeff]*(?:アイテムクラス|レアリティ)\s*[:：]")
JAPANESE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
CLASSES = {
    "弓": "Bows", "クロスボウ": "Crossbows", "クォータースタッフ": "Quarterstaves",
    "クオータースタッフ": "Quarterstaves", "スタッフ": "Staves", "杖": "Staves",
    "ワンド": "Wands", "セプター": "Sceptres", "槍": "Spears", "スピア": "Spears",
    "短剣": "Daggers", "ダガー": "Daggers", "鉤爪": "Claws", "フレイル": "Flails",
    "タリスマン": "Talismans", "トラップ": "Traps", "罠": "Traps",
    "矢筒": "Quivers", "盾": "Shields", "フォーカス": "Foci", "バックラー": "Bucklers",
    "タージ": "Shields", "タワーシールド": "Shields", "クレストシールド": "Shields",
    "Targe": "Shields", "Crest Shield": "Shields", "Tower Shield": "Shields",
    "兜": "Helmets", "ヘルメット": "Helmets", "鎧": "Body Armours", "ボディアーマー": "Body Armours",
    "手袋": "Gloves", "グローブ": "Gloves", "靴": "Boots", "ブーツ": "Boots",
    "指輪": "Rings", "リング": "Rings", "アミュレット": "Amulets", "ベルト": "Belts",
    "ライフフラスコ": "Life Flasks", "マナフラスコ": "Mana Flasks", "チャーム": "Charms",
    "ジュエル": "Jewels", "カレンシー": "Currency", "ウェイストーン": "Waystones",
}
for hand, count in (("片手", "One"), ("両手", "Two")):
    for weapon, kind in (("剣", "Swords"), ("斧", "Axes"), ("メイス", "Maces")):
        for joiner in ("", "の"):
            CLASSES[hand + joiner + weapon] = f"{count} Hand {kind}"

RARITIES = {
    "ノーマル": "Normal", "マジック": "Magic", "レア": "Rare", "ユニーク": "Unique",
    "ジェム": "Gem", "カレンシー": "Currency", "クエスト": "Quest", "占いカード": "Divination Card",
}
LABELS = {
    "アイテムクラス": "Item Class", "レアリティ": "Rarity", "品質": "Quality",
    "物理ダメージ": "Physical Damage", "元素ダメージ": "Elemental Damage",
    "火ダメージ": "Fire Damage", "冷気ダメージ": "Cold Damage", "雷ダメージ": "Lightning Damage",
    "混沌ダメージ": "Chaos Damage", "クリティカルヒット率": "Critical Hit Chance",
    "クリティカル率": "Critical Hit Chance", "秒間アタック回数": "Attacks per Second",
    "秒間攻撃回数": "Attacks per Second", "アーマー": "Armour", "回避力": "Evasion Rating",
    "エナジーシールド": "Energy Shield", "ブロック率": "Block Chance", "スピリット": "Spirit",
    "装備条件": "Requires", "装備要求": "Requirements", "要求値": "Requirements",
    "レベル": "Level", "筋力": "Str", "器用さ": "Dex", "知性": "Int", "メモ": "Note",
    "ソケット": "Sockets", "アイテムレベル": "Item Level", "チャームスロット": "Charm Slots",
}
FLAGS = {"コラプト状態": "Corrupted", "コラプト": "Corrupted", "ミラー状態": "Mirrored",
         "未鑑定": "Unidentified", "分割済み": "Split"}
TAGS = {"暗黙": "implicit", "暗黙モッド": "implicit", "ルーン": "rune", "クラフト": "crafted",
        "増強": "augmented", "増強済み": "augmented", "フラクチャー": "fractured", "冒涜": "desecrated"}
# Some local/global stat identifiers have the same Japanese text. Only merge identical effects.
ALIASES = {
    "移動スピードが#%増加する": "#% increased Movement Speed",
    "移動速度が#%増加する": "#% increased Movement Speed",
    "移動スピードが#%減少する": "#% reduced Movement Speed",
    "アタックスピードが#%増加する": "#% increased Attack Speed",
    "全元素耐性#%": "#% to all Elemental Resistances",
    "弓によるアタックは矢を追加で1本放つ": "Bow Attacks fire an additional Arrow",
}
NUMBER = re.compile(r"[+-]?\d+(?:\.\d+)?")
ROLL = re.compile(r"(?<=\d)\(\s*[+-]?\d+(?:\.\d+)?\s*[-~〜]\s*[+-]?\d+(?:\.\d+)?\s*\)")
SUFFIX = re.compile(r"\s*(\((?:implicit|enchant|rune|crafted|fractured|desecrated|corrupted|augmented)\))$", re.I)
SEPARATOR = "--------"


@lru_cache(maxsize=1)
def _dictionary():
    data = json.loads((Path(__file__).resolve().parents[1] / "data/ja_equipment.json").read_text("utf-8"))
    return data["names"], {**data["mods"], **ALIASES}


def _normalize(line: str) -> str:
    line = unicodedata.normalize("NFKC", line).strip().replace("−", "-").replace("–", "-")
    for tag, en in TAGS.items():
        line = line.replace(f"({tag})", f"({en})")
    return ROLL.sub("", line)


def _mod(line: str) -> str | None:
    if not JAPANESE.search(line):
        return line
    suffix = SUFFIX.search(line)
    key = re.sub(r"\s+", "", line[:suffix.start()] if suffix else line)
    rules = _dictionary()[1]
    if key in rules and "#" not in key:
        translated = rules[key]
    else:
        # Look up the exact pattern. Preserve fixed numbers in phrases like "per 10 Dexterity".
        numbers = list(NUMBER.finditer(key))
        if not 1 <= len(numbers) <= 6:
            return None
        results = set()
        for size in (1, 2):
            for matches in combinations(numbers, size):
                pattern = key
                for m in reversed(matches):
                    pattern = pattern[:m.start()] + "#" + pattern[m.end():]
                template = rules.get(pattern)
                if template and template.count("#") == size:
                    for m in matches:
                        template = template.replace("#", m.group(), 1)
                    results.add(template)
        if len(results) != 1:
            return None
        translated = results.pop()
    return translated + (" " + suffix[1] if suffix else "")


def _base(name: str, magic: bool) -> str | None:
    names = _dictionary()[0]
    if name in names:
        return names[name]
    if not JAPANESE.search(name):
        return name
    if magic:
        # Magic items often carry prefixes around the base on a single line.
        matches = [jp for jp in names if len(jp) >= 3 and jp in name]
        longest = max(matches, key=len, default="")
        if longest and all(s in longest for s in matches):
            return names[longest]
    return None


@dataclass(frozen=True)
class LocalItem:
    normalized: str
    unknown: tuple[str, ...]
    name: str
    base: str
    item_class: str
    mods: tuple[str, ...]


def convert(text: str) -> LocalItem:
    """Build an English parse view while retaining the original display text and every unknown."""
    lines = [_normalize(line) for line in text.lstrip("\ufeff").splitlines() if line.strip()]
    output, unknown, raw_mods, names = [], [], [], []
    rarity = item_class = ""
    in_header = True
    for line in lines:
        if line == SEPARATOR:
            if in_header and names:
                if len(names) > 1:
                    if rarity == "Rare":
                        # Rare names are randomly generated and do not affect PoB2.
                        output.append("Local Rare" if JAPANESE.search(names[0]) else names[0])
                    else:
                        unique = _base(names[0], False)
                        if not unique:
                            unknown.append(names[0])
                        output.append(unique or names[0])
                base = _base(names[-1], rarity == "Magic")
                if not base:
                    unknown.append(names[-1])
                output.append(base or names[-1])
            in_header = False
            output.append(line)
            continue
        if line.startswith("{") and line.endswith("}"):
            continue
        prefix, colon, value = line.partition(":")
        label = LABELS.get(prefix.strip(), prefix.strip())
        if colon and (label in LABELS.values()):
            value = value.strip()
            if label == "Item Class":
                item_class = value
                value = CLASSES.get(value, value)
            elif label == "Rarity":
                rarity = value = RARITIES.get(value, value)
            elif label == "Note":
                continue
            elif label in ("Requires", "Requirements"):
                value = value.replace("レベル", "Level").replace("筋力", "Str").replace("器用さ", "Dex").replace("知性", "Int")
            elif label.endswith("Damage"):
                value = re.sub(r"(?<=\d)\s*(?:から|~|〜)\s*(?=\d)", "-", value)
            if JAPANESE.search(value):
                unknown.append(line)
            output.append(f"{label}: {value}".rstrip())
        elif in_header:
            names.append(line)
        elif line in FLAGS or line.startswith("未鑑定"):
            if line.startswith("未鑑定"):
                unknown.append("未鑑定")
            output.append(FLAGS.get(line, "Unidentified"))
        else:
            raw_mods.append(line)
            translated = _mod(line)
            if not translated or JAPANESE.search(translated):
                unknown.append(line)
            output.append(translated or line)
    if len(names) > 2:
        unknown.append("装備名が複数あります")
    if not names or rarity not in ("Rare", "Unique", "Magic", "Normal"):
        unknown.append("装備名またはレアリティ")
    return LocalItem("\n".join(output), tuple(unknown), names[0] if names else "",
                     names[-1] if names else "", item_class, tuple(raw_mods))
