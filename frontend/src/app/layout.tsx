import type { Metadata } from "next";
import { Cinzel, Inter, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const cinzel = Cinzel({
  subsets: ["latin"],
  weight: ["500", "600", "700"],
  variable: "--font-cinzel",
  display: "swap",
});

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Path of Assistant JP | PoE 2 ビルドアシスタント",
  description:
    "日本語版のPath of Exile 2に対応したビルドアシスタント。ゲーム内のアイテムをコピーして性能を確認したり、PoB2やMobalyticsのビルドを読み込んで装備やスキルを比較できます。",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="ja"
      className={`dark ${cinzel.variable} ${inter.variable} ${jetbrainsMono.variable}`}
    >
      <body className="bg-[#060506] font-sans text-[#e6dfd7] antialiased selection:bg-[#9a2c2c]/40 selection:text-[#f7ead9]">
        {children}
      </body>
    </html>
  );
}
