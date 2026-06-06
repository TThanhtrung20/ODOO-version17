@echo off
echo ===============================================
echo    FORCE PUSH TO GITHUB
echo ===============================================
echo.

cd /d "%~dp0"

echo [1/5] Killing ALL git processes...
taskkill /F /IM git.exe /T >nul 2>&1
taskkill /F /IM git-remote-https.exe /T >nul 2>&1
timeout /t 3 /nobreak >nul

echo [2/5] Removing lock files...
if exist ".git\index.lock" del /F /Q ".git\index.lock" >nul 2>&1
if exist ".git\HEAD.lock" del /F /Q ".git\HEAD.lock" >nul 2>&1

echo [3/5] Checking git status...
git status --short

echo [4/5] Adding and committing changes...
git add .
git commit -m "feat: Add component import scripts and sample products" >nul 2>&1

echo [5/5] Force pushing to GitHub...
git push origin main --force

echo.
if %ERRORLEVEL% EQU 0 (
    echo ===============================================
    echo    ✓ SUCCESS! Code pushed to GitHub!
    echo    Repository: https://github.com/oasis-mobile/odoo-manager
    echo ===============================================
) else (
    echo ===============================================
    echo    X ERROR! Push failed
    echo    Check: 1. Internet connection
    echo           2. GitHub authentication
    echo           3. Repository access
    echo ===============================================
)

echo.
echo Press any key to exit...
pause >nul
