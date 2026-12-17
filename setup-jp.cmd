@echo off
setlocal
chcp 65001 >nul
pushd "%~dp0" || exit /b 1
set "NEXT_TELEMETRY_DISABLED=1"
set "NEXT_PUBLIC_API_URL="
echo Path of Assistant JP - セットアップ
echo [1/3] Python と Node.js を確認します
python -c "import sys; sys.exit(int(sys.version_info[:2] < (3,10) or sys.maxsize <= 2**32))" || goto :python
node -e "process.exit(Number(process.versions.node.split('.')[0]) >= 20 ? 0 : 1)" || goto :node
where npm.cmd >nul 2>&1 || goto :node
echo [2/3] このフォルダー専用の Python 環境を準備します
if not exist "backend\.venv\Scripts\python.exe" (
    python -m venv backend\.venv || goto :error
)
"backend\.venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r backend\requirements.txt || goto :error
echo [3/3] 日本語画面をビルドします
pushd frontend || goto :error
call npm.cmd ci --no-fund --no-audit || goto :frontend_error
call npm.cmd run build || goto :frontend_error
popd
echo セットアップが完了しました。launch_app.vbs から起動できます。
popd
if /i not "%~1"=="--no-pause" pause
exit /b 0
:python
echo Python 3.10 以上の64ビット版をインストールし PATH に追加してください。
goto :error
:node
echo Node.js 20 以上と npm が必要です。
goto :error
:frontend_error
popd
:error
echo セットアップを完了できませんでした。直前のメッセージを確認してください。
popd
if /i not "%~1"=="--no-pause" pause
exit /b 1
