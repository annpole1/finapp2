@echo off
chcp 65001 >nul
title FinApp - Сервер
cd /d "%~dp0backend"
echo Запускаю сервер FinApp на http://127.0.0.1:8000
echo Для остановки нажмите Ctrl+C
echo.
"%~dp0.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
pause
