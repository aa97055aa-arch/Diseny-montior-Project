@echo off
chcp 65001 >nul
echo =========================================
echo 啟動 Disney+ 專案自動備份程序
echo =========================================

:: 切換到專案資料夾
cd /d "c:\coding project\diseny +monitor Project"

echo [備份 1/2] 正在推播最新進度至 GitHub ...
git add .
git commit -m "Auto backup daily reports: %date% %time%"
git push origin main

echo.
echo [備份 2/2] 正在鏡像複製到本地 Vault 保險箱 ...
:: 確保存放路徑存在 (如果沒有會自動建立)
if not exist "C:\coding project\Diseny  Moniter  Vault" mkdir "C:\coding project\Diseny  Moniter  Vault"

:: 使用 robocopy 進行專案鏡像備份
:: /MIR 代表鏡像複製 (會跟來源長得一模一樣)
:: /XD 代表排除以下不需要備份的肥大資料夾 (如 .git, .venv 等)
:: /R:1 /W:1 遇到檔案被占用時，重試 1 次、等待 1 秒就跳過
robocopy "c:\coding project\diseny +monitor Project" "C:\coding project\Diseny  Moniter  Vault" /MIR /XD .git __pycache__ .venv venv .idea .vscode /R:1 /W:1

echo.
echo =========================================
echo 雙重備份（GitHub & 本機 Vault）已完成！
echo =========================================
