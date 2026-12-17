"""Japanese Ctrl+C -> parse / comparison / local PoB2. All fixture items are synthetic."""
import asyncio

import pytest
from fastapi.testclient import TestClient

from app import item_ja, main
from app.agent import _language_directive
from app.client_log import parse_client_log_line
from app.item_compare import compare_item_against_build, infer_candidate_slots
from app.item_parser import is_poe_item_text, parse_poe2_items, parse_single_item
from app.item_translate import translate_item_to_english
from app.pob_engine import PobEngine, find_pob2_install

BOW = """アイテムクラス: 弓
レアリティ: レア
霜の一撃
デュアルストリングボウ
--------
品質: +20% (augmented)
物理ダメージ: 100-200 (augmented)
冷気ダメージ: 20-40
クリティカルヒット率: 6.50%
秒間アタック回数: 1.50
--------
装備条件：レベル 60, 120 器用さ
--------
ソケット: S S
--------
アイテムレベル: 75
--------
全てのアタックスキルのレベル +2
物理ダメージが120%増加する
20から40の冷気ダメージを追加する
雷耐性 +28%"""
EN = """Item Class: Bows
Rarity: Rare
Winter Strike
Dualstring Bow
--------
Quality: +20% (augmented)
Physical Damage: 100-200 (augmented)
Cold Damage: 20-40
Critical Hit Chance: 6.50%
Attacks per Second: 1.50
--------
Requires: Level 60, 120 Dex
--------
Sockets: S S
--------
Item Level: 75
--------
+2 to Level of all Attack Skills
120% increased Physical Damage
Adds 20 to 40 Cold Damage
+28% to Lightning Resistance"""
RING = """アイテムクラス：指輪
レアリティ：レア
紅の輪
鉄の指輪
--------
アイテムレベル: 80
--------
火耐性 +12% (implicit)
--------
{ プレフィックスモッド「試験」 (ティア: 2) — ライフ }
最大ライフ +95(90-99)
混沌耐性 +21(20-23)%
全ての元素耐性 +8%
低ライフ時に火耐性 +30%"""
BUILD = {"variants": [{"items": [
    {"name": "Reference", "slot": "mainHand", "stats": ["Physical Damage: 80-160", "Attacks per Second: 1.40"]},
    {"name": "Old ring", "slot": "leftRing", "modifiers": ["+10% to Fire Resistance while on Low Life"]},
]}]}


def test_mixed_copies_and_japanese_with_english_names():
    mixed = (BOW + "\n" + EN + "\n" + RING).replace("\n", "\r\n")
    jp, en, ring = parse_poe2_items(mixed)
    for field in ("dps", "item_level", "quality", "item_class", "rarity", "resistances", "properties"):
        assert jp[field] == en[field]
    assert jp["dps"]["total_dps"] == 270
    assert jp["english_mods"] == en["mods"]
    assert jp["name"] == "霜の一撃" and jp["english_base"] == "Dualstring Bow"
    english_names = BOW.replace("霜の一撃\nデュアルストリングボウ", "Winter Strike\nDualstring Bow")
    assert item_ja.convert(english_names).normalized == EN
    assert ring["highlights"]["max_life"] == 95
    assert ring["resistances"] == {"fire": 20, "chaos": 21, "cold": 8, "lightning": 8, "total_elemental_res": 36}
    assert compare_item_against_build(RING, BUILD)["deltas"]["resistances"]["fire"] == 20


@pytest.mark.parametrize("label,expected", [
    ("弓", "mainHand"), ("クォータースタッフ", "mainHand"), ("タリスマン", "mainHand"),
    ("矢筒", "offHand"), ("盾", "offHand"), ("指輪", "leftRing"), ("アミュレット", "amulet"),
    ("ベルト", "belt"), ("兜", "helmet"), ("手袋", "gloves"), ("鎧", "body"), ("靴", "boots"),
])
def test_japanese_slots(label, expected):
    parsed = parse_single_item(BOW.replace("クラス: 弓", "クラス: " + label))
    assert infer_candidate_slots(parsed)[0] == expected


def test_armour_movement_and_special_flags():
    boots = """アイテムクラス: 靴
レアリティ: レア
夜の歩み
生皮のブーツ
--------
回避力: 148 (augmented)
アーマー: 95
エナジーシールド: 24
--------
移動スピードが３０％増加する
最大ライフ ＋１０２
--------
コラプト状態"""
    parsed = parse_single_item(boots)
    assert parsed["defences"] == {"armour": 95, "evasion_rating": 148, "energy_shield": 24}
    assert parsed["highlights"] == {"movement_speed": 30, "max_life": 102}
    assert parsed["properties"]["corrupted"] and "untranslated" not in parsed
    assert is_poe_item_text(boots) and not is_poe_item_text("普通の会話です。")


def test_unknown_is_not_graded_or_sent_to_cli(monkeypatch):
    unknown = BOW + "\n未知の効果が12%増加する"
    async def forbidden(*args):
        raise AssertionError("Japanese equipment must stay local")
    assert not asyncio.run(translate_item_to_english(unknown, runner=forbidden))["ok"]
    assert asyncio.run(translate_item_to_english(BOW, runner=forbidden))["ok"]
    mock_api(monkeypatch)
    monkeypatch.setattr(main, "translate_item_to_english", forbidden)
    client = TestClient(main.app)
    for raw in ("普通の会話", BOW + "\n" + EN, "アイテムクラス: 弓\n--------\n???"):
        assert client.post("/api/overlay/compare-item", json={"raw_text": raw}).status_code == 400
    res = client.post("/api/overlay/compare-item", json={"raw_text": unknown, "source": "clipboard"})
    cmp = res.json()["comparison"]
    assert cmp["verdict"] == "inspect" and "未知の効果" in cmp["warnings"][0]
    assert "character_pending" not in cmp and "character" not in cmp["deltas"]


def mock_api(monkeypatch):
    monkeypatch.setattr(main, "_resolve_active_overlay_session", lambda sid: {"id": "ja", "loaded_build": BUILD})
    monkeypatch.setattr(main, "read_build_xml", lambda build: "<PathOfBuilding2/>")
    monkeypatch.setattr(main.overlay_hub, "record_comparison", lambda *a, **kw: None)


def test_clipboard_api_and_synchronous_translation(monkeypatch):
    mock_api(monkeypatch)
    calls = []
    def compare(xml, item):
        calls.append(item)
        return {"ok": True, "base": {"CombinedDPS": 100}, "slots": [
            {"slot": "Weapon 1", "stats": {"CombinedDPS": 85}}]}
    monkeypatch.setattr(main.pob_engine, "compare_item", compare)
    client = TestClient(main.app)
    assert client.post("/api/parse-item", json={"raw_text": BOW + "\n" + RING}).json()["count"] == 2
    cmp = client.post("/api/overlay/compare-item", json={"raw_text": BOW, "source": "clipboard"}).json()["comparison"]
    assert calls == [EN.replace("Winter Strike", "Local Rare")]
    assert cmp["matched_slot"] == "mainHand" and cmp["deltas"]["dps"]["pct"] == 60.7
    assert cmp["deltas"]["character"]["dps_pct"] == -15 and cmp["verdict"] == "downgrade"
    assert "character_pending" not in cmp


def test_log_and_prompt():
    line = "2026/12/15 13:40:01 [INFO Client 123] : "
    assert parse_client_log_line(line + "テスト (モンク)はレベル90になりました")["character_level"] == 90
    assert parse_client_log_line(line + "隠れ家に入りました。")["zone"] == "隠れ家"
    assert "Japanese" in _language_directive("この弓は強い？")


@pytest.mark.skipif(find_pob2_install() is None, reason="Requires local Windows PoB2")
def test_japanese_matches_english_with_real_pob():
    xml = ('<PathOfBuilding2><Build level="75" className="Ranger" ascendClassName="None" '
           'targetVersion="0_1" mainSocketGroup="1"/><Items/><Skills/><Tree/><Config/></PathOfBuilding2>')
    engine = PobEngine()
    try:
        jp = engine.compare_item(xml, item_ja.convert(BOW).normalized)
        en = engine.compare_item(xml, EN)
        assert jp and en and jp["ok"] and en["ok"]
        assert jp["slots"] and jp["slots"] == en["slots"]
        assert any(slot["slot"] == "Weapon 1" for slot in jp["slots"])
    finally:
        engine.shutdown()


def test_old_pob_does_not_silently_use_a_different_tree(tmp_path):
    from app.pob_engine import supports_build_tree
    xml = '<PathOfBuilding2><Tree activeSpec="2"><Spec treeVersion="0_5"/><Spec treeVersion="1_0"/></Tree></PathOfBuilding2>'
    assert not supports_build_tree(tmp_path, xml)
    tree = tmp_path / "TreeData/1_0/tree.lua"
    tree.parent.mkdir(parents=True)
    tree.touch()
    assert supports_build_tree(tmp_path, xml)


def test_windows_clipboard_watch_to_fastapi(monkeypatch):
    import overlay_app as native
    mock_api(monkeypatch)
    client = TestClient(main.app)
    # Exercise the real poll and switching logic without opening the user's clipboard or changing focus.
    monkeypatch.setattr(native, "_get_clipboard_seq", lambda: 12)
    monkeypatch.setattr(native, "_read_clipboard_text", lambda: BOW.replace("\\n", "\\r\\n"))
    controller = native.OverlayController(8765)
    controller._last_clip_seq = 11
    results = []
    def post(url, body, timeout):
        assert body["source"] == "clipboard"
        result = client.post("/api/overlay/compare-item", json=body).json()
        results.append(result)
        return result
    monkeypatch.setattr(native, "_http_post_json", post)
    monkeypatch.setattr(controller, "set_mode", lambda mode, activate: results.append((mode, activate)))
    monkeypatch.setattr(controller._stop_event, "is_set", iter([False, True]).__next__)
    controller._clipboard_and_focus_loop()
    assert results[0]["comparison"]["candidate"]["dps"]["total_dps"] == 270
    assert results[1] == ("compare", False)
