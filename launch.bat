@echo off
chcp 65001 >nul
title FinApp
cd /d "%~dp0"

echo Запускаю сервер FinApp...
start "FinApp-Server" /min cmd /c "cd /d ""%~dp0backend"" && ""%~dp0.venv\Scripts\python.exe"" -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
timeout /t 5 /nobreak >nul

echo Запускаю приложение FinApp...
"%~dp0.venv\Scripts\python.exe" main.py

echo.
echo Приложение закрыто. Останавливаю сервер...
taskkill /fi "WINDOWTITLE eq FinApp-Server*" /f >nul 2>&1
echo Готово.
pause
