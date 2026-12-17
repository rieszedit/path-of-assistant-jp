"use client";

import { rarityLabel } from "@/lib/itemLabels";

import { useState } from "react";
import { Calculator, Check, ClipboardPaste, X } from "lucide-react";
import { ParsedPoEItem, parsePoE2Items } from "@/lib/api";

interface ItemPasteModalProps {
  isOpen: boolean;
  onClose: () => void;
  onInsert: (rawItemText: string) => void;
}

export default function ItemPasteModal({
  isOpen,
  onClose,
  onInsert,
}: ItemPasteModalProps) {
  const [rawText, setRawText] = useState("");
  const [parsed, setParsed] = useState<ParsedPoEItem[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (!isOpen) return null;

  const handlePreview = async () => {
    if (!rawText.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const items = await parsePoE2Items(rawText);
      if (items.length === 0) {
        setError(
          "アイテムを認識できませんでした。ゲーム内で装備にカーソルを合わせてCtrl+Cでコピーし、もう一度貼り付けてください。"
        );
      }
      setParsed(items);
    } catch (err) {
      setError(err instanceof Error ? err.message : "アイテムを解析できませんでした。");
    } finally {
      setLoading(false);
    }
  };

  const handleInsert = () => {
    if (!rawText.trim()) return;
    onInsert(rawText.trim());
    setRawText("");
    setParsed(null);
    setError(null);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm">
      <div className="max-h-[90dvh] w-full max-w-2xl overflow-y-auto rounded-lg border border-[#4f2428] bg-[#0d0809] shadow-[0_24px_64px_rgba(0,0,0,0.88)]">
        <div className="flex items-center justify-between border-b border-[#2a1618] px-5 py-4">
          <div className="flex items-center gap-2.5">
            <ClipboardPaste className="h-5 w-5 text-[#dfba78]" />
            <div>
              <h2 className="font-display text-base font-semibold text-[#f3e9dc]">
                アイテムを貼り付ける
              </h2>
              <p className="text-xs text-[#9c8985]">
                ゲーム内で装備にカーソルを合わせてCtrl+Cでコピーし、下の欄に貼り付けてください。日本語・英語のどちらも複数まとめて解析できます。
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="rounded p-1.5 text-[#9c8985] transition hover:bg-[#1d1012] hover:text-[#f3e9dc]"
            aria-label="閉じる"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="space-y-4 p-5">
          <textarea
            value={rawText}
            aria-label="コピーしたアイテムのテキスト"
            onChange={(e) => {
              setRawText(e.target.value);
              setParsed(null);
              setError(null);
            }}
            rows={8}
            placeholder={`アイテムクラス: 弓\nレアリティ: レア\nテストの弓\n粗雑な弓\n--------\n物理ダメージ: 80-160\n秒間アタック回数: 1.50\n…`}
            className="w-full rounded border border-[#3a1e20] bg-[#070506] p-3 font-mono text-xs text-[#e6ddd4] placeholder:text-[#695552] focus:border-[#9a2c2c] focus:outline-none"
          />

          {error && (
            <div className="rounded border border-[#8f2929]/60 bg-[#240d0f] px-3 py-2 text-xs text-[#f2a7a7]">
              {error}
            </div>
          )}

          {parsed && parsed.length > 0 && (
            <div className="space-y-2.5 rounded border border-[#4a2225] bg-[#090607] p-3.5">
              <div className="flex items-center gap-1.5 text-xs font-medium text-[#dfba78]">
                <Check className="h-4 w-4" />
                解析結果（{parsed.length}件）
              </div>
              <div className="grid gap-2.5 sm:grid-cols-2">
                {parsed.map((item, idx) => (
                  <div
                    key={idx}
                    className="rounded border border-[#331a1c] bg-[#120a0b] p-3 text-xs"
                  >
                    <div className="font-semibold text-[#dfba78]">
                      {item.name || item.base_type}
                    </div>
                    <div className="text-[#9e8c88]">
                      {rarityLabel(item.rarity)} {item.base_type}{" "}
                      {item.item_level ? `・ アイテムレベル ${item.item_level}` : ""}
                    </div>
                    {item.english_base && item.english_base !== item.base_type && (
                      <div className="text-[#bfaca4]">{item.english_base}</div>
                    )}
                    {item.untranslated?.length ? (
                      <div className="mt-2 text-amber-300">
                        未対応の項目があります。{item.untranslated.slice(0, 3).join(" / ")}
                      </div>
                    ) : null}
                    {item.dps && (
                      <div className="mt-2 grid grid-cols-1 gap-1 font-mono sm:grid-cols-2 text-[11px] text-[#e6ddd4]">
                        <div>武器DPS {item.dps.total_dps}</div>
                        <div>物理DPS {item.dps.physical_dps}</div>
                        <div>元素DPS {item.dps.elemental_dps}</div>
                        <div>秒間攻撃回数 {item.dps.attacks_per_second}</div>
                      </div>
                    )}
                    {item.resistances && (
                      <div className="mt-1.5 font-mono text-[11px] text-[#dfba78]">
                        元素耐性合計 {item.resistances.total_elemental_res ?? 0}%
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="flex flex-wrap items-center justify-end gap-2.5">
            <button
              type="button"
              onClick={handlePreview}
              disabled={loading || !rawText.trim()}
              className="inline-flex items-center gap-1.5 rounded border border-[#4a2225] bg-[#190e10] px-3.5 py-2 text-xs font-medium text-[#dfba78] transition hover:border-[#9a2c2c] disabled:opacity-50"
            >
              <Calculator className="h-3.5 w-3.5" />
              {loading ? "計算中…" : "性能を確認"}
            </button>
            <button
              type="button"
              onClick={handleInsert}
              disabled={!rawText.trim()}
              className="inline-flex items-center gap-1.5 rounded bg-gradient-to-r from-[#8f2626] to-[#b53535] px-4 py-2 text-xs font-semibold text-white shadow-[0_0_14px_rgba(181,53,53,0.3)] transition hover:brightness-110 disabled:opacity-50"
            >
              チャットに追加
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
