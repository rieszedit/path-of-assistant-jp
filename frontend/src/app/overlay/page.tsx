import type { Metadata } from "next";
import OverlayHUD from "@/components/OverlayHUD";

export const metadata: Metadata = {
  title: "Path of Assistant JP — ゲーム内オーバーレイ",
  description:
    "Path of Exile 2でコピーした装備を比較できます。エリアやレベルの表示とAIへの相談にも対応しています。",
};

export default function OverlayPage() {
  return <OverlayHUD />;
}
