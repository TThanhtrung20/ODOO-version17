@echo off
echo ========================================
echo    CAP NHAT CODE TU MAIN
echo ========================================
echo.

cd /d "%~dp0"

echo [1/3] Luu code dang lam...
git stash

echo [2/3] Chuyen ve main va cap nhat...
git checkout main
git pull origin main

echo [3/3] Tra lai code da luu...
git stash pop

echo.
echo ========================================
echo    HOAN THANH!
echo ========================================
echo.
pause
