@echo off
echo ========================================
echo    PUSH CODE VA TAO PULL REQUEST
echo ========================================
echo.

cd /d "%~dp0"

REM Lay ten branch hien tai
for /f "tokens=*" %%a in ('git branch --show-current') do set current_branch=%%a

if "%current_branch%"=="main" (
    echo LOI: Ban dang o branch main!
    echo Khong duoc push truc tiep len main.
    echo Vui long tao branch moi bang create_branch.bat
    pause
    exit /b
)

echo Branch hien tai: %current_branch%
echo.

REM Hoi commit message
set /p commit_msg="Commit message (VD: feat: Add reports): "

if "%commit_msg%"=="" (
    echo Loi: Chua nhap commit message!
    pause
    exit /b
)

echo.
echo [1/4] Them files...
git add .

echo [2/4] Commit...
git commit -m "%commit_msg%"

echo [3/4] Push len GitHub...
git push origin %current_branch%

echo [4/4] Tao Pull Request...
echo.
echo ========================================
echo Vao link nay de tao Pull Request:
echo https://github.com/oasis-mobile/odoo-manager/compare/%current_branch%?expand=1
echo ========================================
echo.
echo Hoac:
echo 1. Vao https://github.com/oasis-mobile/odoo-manager
echo 2. Click nut "Compare ^& pull request"
echo 3. Dien thong tin va chon nguoi review
echo 4. Click "Create pull request"
echo.
pause
