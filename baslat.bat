@echo off
chcp 65001 > nul
cd /d "%~dp0"

if exist "dist\KelebekSinavSistemi\KelebekSinavSistemi.exe" (
    start "" "dist\KelebekSinavSistemi\KelebekSinavSistemi.exe"
    exit /b
)

echo ======================================================
echo    🦋 KELEBEK SINAV DAĞITIM SİSTEMİ BAŞLATILIYOR...
echo ======================================================
echo.
py main.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Bir hata olustu.
    pause
)
