@echo off
echo ===============================================
echo    AUTO PUSH TO GITHUB
echo ===============================================
echo.

cd /d "%~dp0"

echo [1/6] Killing git processes...
taskkill /F /IM git.exe /T >nul 2>&1
timeout /t 2 /nobreak >nul

echo [2/6] Removing lock files...
del /F /Q ".git\index.lock" >nul 2>&1

echo [3/6] Cleaning directories...
rmdir /S /Q "addons\hello_odoo" >nul 2>&1
rmdir /S /Q "addons\smart_procurement\models" >nul 2>&1

echo [4/6] Resetting git state...
git reset --hard HEAD
git clean -fd

echo [5/6] Pulling from GitHub...
git pull origin main --rebase --no-edit

echo [6/6] Pushing to GitHub...
git push origin main --force

echo.
if %ERRORLEVEL% EQU 0 (
    echo ===============================================
    echo    SUCCESS! Code pushed to GitHub!
    echo    https://github.com/oasis-mobile/odoo-manager
    echo ===============================================
) else (
    echo ===============================================
    echo    ERROR! Push failed. 
    echo    Please check network or GitHub access.
    echo ===============================================
)

echo.
pause
