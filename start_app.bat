@echo off
chcp 65001 >nul
title FinApp - Приложение
cd /d "%~dp0"
echo Запускаю приложение FinApp...
echo Перед запуском убедитесь, что сервер запущен (start_server.bat)
echo.
"%~dp0.venv\Scripts\python.exe" main.py
pause
