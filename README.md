# Path of Assistant JP

日本語版 Path of Exile 2 でコピーした装備をそのまま確認できる Windows 向けの非公式ツールです。[Path of Assistant](https://github.com/ariftahab/path-of-assistant) をベースに日本語の画面とローカル変換を追加しました。

**[日本語版をダウンロード](https://github.com/rieszedit/path-of-assistant-jp/releases/latest)**　·　[読み取り不具合を報告](https://github.com/rieszedit/path-of-assistant-jp/issues/new/choose)　·　[本家の機能と開発資料](README.upstream.md)

<img src="assets/jp-overlay.png" width="330" alt="テスト用の弓を日本語のオーバーレイに貼り付けて武器DPSを表示した例">

## Windows で始める

1. 64ビット版の [Python](https://www.python.org/downloads/windows/) と [Node.js](https://nodejs.org/) を用意します。Python 3.10以上と Node.js 20以上が必要です。Python はインストール時に PATH への追加を選びます。
2. Releases の ZIP を展開して `setup-jp.cmd` を実行します。初回はネット接続が必要です。専用の Python 環境を作り、依存パッケージを取得して画面をビルドします。
3. `launch_app.vbs` を実行します。ブラウザで開く場合は起動後に [ローカル画面](http://127.0.0.1:8765/) にアクセスしてください。
4. 「アイテムを貼り付ける」を開き、ゲーム内で装備にカーソルを合わせて **Ctrl+C**。画面に貼り付けて「性能を確認」を押します。ゲームの言語設定は日本語のままで使えます。

装備の貼り付けや武器DPSの計算にAIの契約は不要です。アップデートの際は起動中のアプリを閉じてから新版のフォルダーでセットアップしてください。

![複数の装備を解析した結果](assets/jp-preview.png)

## 現在の装備と比較する

- [Path of Building Community PoE2](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/releases) で現在のビルドを保存します。対象のスキル・武器セット・敵の条件を確認してください。
- 画面上部の「PoB2を更新」でローカルの保存データを読み込みます。ビルドコードからの読み込みにも対応します。装備やスキルを変更した後は保存して再度読み込んでください。
- 「オーバーレイ」を開いて1件ずつ装備をコピーします。通常画面の貼り付けでは複数件をまとめて解析できます。
- ゲームはウィンドウ表示またはボーダーレス表示で使用してください。最前面表示には Windows の WebView2 が必要です。表示キーは「ビルド・設定」で変更できます。ブラウザ用の [比較画面](http://127.0.0.1:8765/overlay) では手動で貼り付けます。

### 数値の見方

**武器DPS** は武器に表示されたダメージと秒間アタック回数から算出します。**キャラクターDPS** は読み込んだビルドと互換性のある PoB2 がローカルで装備交換を計算できた場合に表示します。計算対象は PoB2 で選択している条件です。実戦での命中数や状態異常の維持率は保証できません。

日本語の装備名と効果文を同梱の辞書で照合します。レアのランダム名は画面に残し、PoB2 には計算用の名前で渡します。詳細コピーでロール範囲が付いている場合は実数を使用します。

- 新しいMODや固有のフレーバーテキストなど未対応の行があると判定を保留します。PoB2側で読み取れない行も警告を確認してください。
- PoB2を検出できない場合やビルドが未対応の場合は単体の性能や簡易比較を表示します。独自のインストール先では `backend/.env` の `POB2_INSTALL_DIR` に `Launch.lua` と `lua51.dll` があるフォルダーを指定します。
- パッシブツリー・Wiki・外部ガイド由来の固有名や効果文などには英語が残ります。全アイテム、全リーグの効果を網羅した辞書ではありません。

## AI相談とデータの扱い

日本語装備の比較はローカルで処理します。未変換の日本語装備を翻訳目的でAIへ自動送信しません。オーバーレイの自動比較を有効にするとクリップボードの更新を監視します。「ビルド・設定」でオフにできます。

AI相談は任意です。利用時は [設定手順](SETUP.md) に沿って対応CLIを導入して認証し、`backend/.env.example` を `backend/.env` にコピーして `CLI_PROVIDER` を設定します。Codex CLI なら `CLI_PROVIDER=codex` です。既に設定がある場合は上書きしないでください。

AI相談では質問・添付・ビルド情報等が選択したCLIやサービスへ渡ります。外部のガイド・画像・Wiki等の読み込みでも通信します。日本語・英語以外の装備では [本家由来の自動翻訳](backend/app/item_translate.py) がAIを呼ぶ場合があります。個人用のサーバーはローカル接続のままお使いください。ログや設定ファイル、会話DBは公開しないでください。

## テストと開発

```powershell
cd backend
.\.venv\Scripts\python.exe -X utf8 -m pytest -q
cd ..\frontend
npm run build
```

日本語版のテストは [test_japanese_client.py](backend/tests/test_japanese_client.py) を参照してください。ゲームを起動せずにコピー検出とAPIを検証します。実PoB2の比較テストは対応環境でのみ実行します。辞書を更新する場合は [build_ja_lexicon.py](backend/scripts/build_ja_lexicon.py) を使用します。通常の利用時に辞書の再生成は必要ありません。

## ライセンス

[本家のMITライセンス](LICENSE) と [辞書データの出典・ライセンス](THIRD_PARTY_NOTICES.md) を参照してください。Path of Exile 2 は Grinding Gear Games のゲームです。本プロジェクトは同社および本家開発者の公式製品ではありません。
