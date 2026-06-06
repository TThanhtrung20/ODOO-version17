@echo off
echo ========================================
echo    CAI DAT THU VIEN CHO TEST SCRIPTS
echo ========================================
echo.

cd /d "%~dp0"

echo [1/2] Cai dat odoorpc...
pip install odoorpc

echo.
echo [2/2] Cai dat openpyxl...
pip install openpyxl

echo.
echo ========================================
echo    HOAN THANH!
echo ========================================
echo.
echo Bay gio ban co the chay:
echo   python test_production_order.py
echo.
pause
