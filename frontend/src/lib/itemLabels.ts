// Keep slot keys and rarity values unchanged in the API and drag payloads.
const slots = new Map([
  ["mainHand", "メインハンド"],
  ["offHand", "オフハンド・矢筒"],
  ["helmet", "兜"],
  ["body", "鎧"],
  ["gloves", "手袋"],
  ["boots", "ブーツ"],
  ["amulet", "アミュレット"],
  ["belt", "ベルト"],
  ["leftRing", "指輪（左）"],
  ["rightRing", "指輪（右）"],
  ["extraRing", "指輪（追加）"],
  ["flask1", "フラスコ 1"],
  ["flask2", "フラスコ 2"],
  ["charm1", "チャーム 1"],
  ["charm2", "チャーム 2"],
  ["charm3", "チャーム 3"],
]);

const rarities = new Map([
  ["unique", "ユニーク"],
  ["rare", "レア"],
  ["magic", "マジック"],
  ["normal", "ノーマル"],
  ["currency", "カレンシー"],
  ["gem", "ジェム"],
]);

export function slotLabel(slot?: string | null, fallback?: string | null): string {
  return slots.get(slot ?? "") ?? fallback ?? slot ?? "";
}

export function rarityLabel(rarity?: string | null): string {
  return rarities.get(rarity?.toLowerCase() ?? "") ?? rarity ?? "";
}
