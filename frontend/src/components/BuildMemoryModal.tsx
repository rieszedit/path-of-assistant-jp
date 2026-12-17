"use client";

import { rarityLabel } from "@/lib/itemLabels";

import { useEffect, useState } from "react";
import { BookmarkCheck, Plus, Save, Trash2, X } from "lucide-react";
import { CharacterMemory } from "@/lib/api";

interface BuildMemoryModalProps {
  isOpen: boolean;
  sessionTitle: string;
  memory: CharacterMemory;
  onClose: () => void;
  onSave: (title: string, memory: CharacterMemory) => Promise<void>;
}

export default function BuildMemoryModal({
  isOpen,
  sessionTitle,
  memory,
  onClose,
  onSave,
}: BuildMemoryModalProps) {
  const [title, setTitle] = useState(sessionTitle);
  const [className, setClassName] = useState(memory.class_name);
  const [ascendancy, setAscendancy] = useState(memory.ascendancy);
  const [stage, setStage] = useState(memory.level_or_stage);
  const [skillsText, setSkillsText] = useState((memory.main_skills || []).join(", "));
  const [passiveNodes, setPassiveNodes] = useState<string[]>(memory.passive_nodes || []);
  const [newNode, setNewNode] = useState("");
  const [items, setItems] = useState(memory.equipped_items || []);
  const [notes, setNotes] = useState(memory.notes || "");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!isOpen) return;
    setTitle(sessionTitle === "New Build Session" ? "" : sessionTitle);
    setClassName(memory.class_name || "");
    setAscendancy(memory.ascendancy || "");
    setStage(memory.level_or_stage || "");
    setSkillsText((memory.main_skills || []).join(", "));
    setPassiveNodes(memory.passive_nodes || []);
    setItems(memory.equipped_items || []);
    setNotes(memory.notes || "");
  }, [isOpen, sessionTitle, memory]);

  if (!isOpen) return null;

  const handleAddNode = () => {
    const clean = newNode.trim();
    if (!clean) return;
    if (!passiveNodes.some((n) => n.toLowerCase() === clean.toLowerCase())) {
      setPassiveNodes([...passiveNodes, clean]);
    }
    setNewNode("");
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      const updated: CharacterMemory = {
        class_name: className.trim(),
        ascendancy: ascendancy.trim(),
        level_or_stage: stage.trim(),
        main_skills: skillsText
          .split(/[,、，]/)
          .map((s) => s.trim())
          .filter(Boolean),
        equipped_items: items,
        passive_nodes: passiveNodes,
        notes: notes.trim(),
      };
      await onSave(title.trim() || sessionTitle, updated);
      onClose();
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-4 backdrop-blur-sm">
      <div className="flex max-h-[88vh] w-full max-w-2xl flex-col rounded-lg border border-[#4f2428] bg-[#0d0809] shadow-[0_24px_64px_rgba(0,0,0,0.88)]">
        <div className="flex items-center justify-between border-b border-[#2a1618] px-5 py-4">
          <div className="flex items-center gap-2.5">
            <BookmarkCheck className="h-5 w-5 text-[#dfba78]" />
            <div>
              <h2 className="font-display text-base font-semibold text-[#f3e9dc]">
                ビルドメモ
              </h2>
              <p className="text-xs text-[#9c8985]">
                チャットやPoB2の読み込みで自動更新されます。このチャットで使う装備や目標をここで編集できます。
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

        <div className="flex-1 space-y-4 overflow-y-auto p-5 text-xs">
          <div>
            <label className="mb-1 block text-[#b8a5a1]">チャット名</label>
            <input
              value={title}
              placeholder="新しいチャット"
              onChange={(e) => setTitle(e.target.value)}
              className="w-full rounded border border-[#3a1e20] bg-[#070506] px-3 py-2 text-sm text-[#f3e9dc] focus:border-[#9a2c2c] focus:outline-none"
            />
          </div>

          <div className="grid gap-3 sm:grid-cols-3">
            <div>
              <label className="mb-1 block text-[#b8a5a1]">クラス</label>
              <input
                value={className}
                onChange={(e) => setClassName(e.target.value)}
                placeholder="レンジャー"
                className="w-full rounded border border-[#3a1e20] bg-[#070506] px-3 py-2 text-[#f3e9dc] focus:border-[#9a2c2c] focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-[#b8a5a1]">アセンダンシー</label>
              <input
                value={ascendancy}
                onChange={(e) => setAscendancy(e.target.value)}
                placeholder="デッドアイ"
                className="w-full rounded border border-[#3a1e20] bg-[#070506] px-3 py-2 text-[#f3e9dc] focus:border-[#9a2c2c] focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1 block text-[#b8a5a1]">レベル・進行状況</label>
              <input
                value={stage}
                onChange={(e) => setStage(e.target.value)}
                placeholder="Lv 82・T15マップ"
                className="w-full rounded border border-[#3a1e20] bg-[#070506] px-3 py-2 text-[#f3e9dc] focus:border-[#9a2c2c] focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="mb-1 block text-[#b8a5a1]">メインスキル（読点・カンマ区切り）</label>
            <input
              value={skillsText}
              onChange={(e) => setSkillsText(e.target.value)}
              placeholder="Lightning Arrow, Lightning Rod, Herald of Thunder"
              className="w-full rounded border border-[#3a1e20] bg-[#070506] px-3 py-2 text-[#f3e9dc] focus:border-[#9a2c2c] focus:outline-none"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-[#b8a5a1]">
              記録中のパッシブ（{passiveNodes.length}）
            </label>
            <div className="mb-2 flex flex-wrap gap-1.5">
              {passiveNodes.map((node) => (
                <span
                  key={node}
                  className="inline-flex items-center gap-1 rounded border border-[#5c4527]/60 bg-[#19120b] px-2 py-1 text-[#dfba78]"
                >
                  {node}
                  <button
                    type="button"
                    onClick={() => setPassiveNodes(passiveNodes.filter((n) => n !== node))}
                    className="opacity-70 hover:opacity-100"
                    aria-label={`${node} を削除`}
                  >
                    <X className="h-3 w-3" />
                  </button>
                </span>
              ))}
              {passiveNodes.length === 0 && (
                <span className="text-[#7c6a66]">
                  チャットで話題にしたパッシブやPoB2から読み込んだノードがここに表示されます。
                </span>
              )}
            </div>
            <div className="flex gap-2">
              <input
                aria-label="追加するパッシブ"
                value={newNode}
                onChange={(e) => setNewNode(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.nativeEvent.isComposing && e.keyCode !== 229) {
                    e.preventDefault();
                    handleAddNode();
                  }
                }}
                placeholder="キーストーン・ノータブルを追加（例 Arcane Archery）"
                className="flex-1 rounded border border-[#3a1e20] bg-[#070506] px-3 py-1.5 text-[#f3e9dc] focus:border-[#9a2c2c] focus:outline-none"
              />
              <button
                type="button"
                onClick={handleAddNode}
                aria-label="パッシブを追加"
                className="inline-flex items-center gap-1 rounded border border-[#4a2225] bg-[#190e10] px-3 py-1.5 text-[#dfba78] hover:border-[#9a2c2c]"
              >
                <Plus className="h-3.5 w-3.5" /> 追加
              </button>
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-[#b8a5a1]">
              記録中のアイテム（{items.length}）
            </label>
            {items.length === 0 ? (
              <div className="rounded border border-[#2c1618] bg-[#090607] p-3 text-[#7c6a66]">
                ゲーム内でCtrl+Cでコピーしたアイテムをチャットに貼り付けて送信すると自動で保存されます。
              </div>
            ) : (
              <div className="grid gap-2 sm:grid-cols-2">
                {items.map((item, idx) => (
                  <div
                    key={`${item.name}-${idx}`}
                    className="flex items-start justify-between gap-2 rounded border border-[#331a1c] bg-[#120a0b] p-2.5"
                  >
                    <div className="min-w-0">
                      <div className="truncate font-semibold text-[#dfba78]">
                        {item.name || item.base_type}
                      </div>
                      <div className="text-[11px] text-[#9e8c88]">
                        {rarityLabel(item.rarity)} {item.base_type}
                      </div>
                      {item.dps && (
                        <div className="mt-1 font-mono text-[11px] text-[#e6ddd4]">
                          DPS {item.dps.total_dps}（物理 {item.dps.physical_dps} / 元素 {item.dps.elemental_dps}）
                        </div>
                      )}
                    </div>
                    <button
                      type="button"
                      onClick={() => setItems(items.filter((_, i) => i !== idx))}
                      className="rounded p-1 text-[#8c7470] hover:bg-[#240e10] hover:text-[#f2a7a7]"
                      title="メモから削除"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div>
            <label className="mb-1 block text-[#b8a5a1]">
              メモ（耐性・スピリット・装備更新の目標など）
            </label>
            <textarea
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              rows={3}
              placeholder="例　各元素耐性75%、スピリット120。より火力の高い弓を探している。"
              className="w-full rounded border border-[#3a1e20] bg-[#070506] p-2.5 text-[#f3e9dc] placeholder:text-[#695552] focus:border-[#9a2c2c] focus:outline-none"
            />
          </div>
        </div>

        <div className="flex items-center justify-end gap-2.5 border-t border-[#2a1618] px-5 py-3.5">
          <button
            type="button"
            onClick={onClose}
            className="rounded border border-[#3a1e20] bg-[#130a0b] px-3.5 py-2 text-xs text-[#d1c5be] hover:border-[#7a2a2e]"
          >
            キャンセル
          </button>
          <button
            type="button"
            onClick={handleSave}
            disabled={saving}
            className="inline-flex items-center gap-1.5 rounded bg-gradient-to-r from-[#8f2626] to-[#b53535] px-4 py-2 text-xs font-semibold text-white shadow-[0_0_14px_rgba(181,53,53,0.3)] hover:brightness-110 disabled:opacity-50"
          >
            <Save className="h-3.5 w-3.5" />
            {saving ? "保存中…" : "メモを保存"}
          </button>
        </div>
      </div>
    </div>
  );
}
