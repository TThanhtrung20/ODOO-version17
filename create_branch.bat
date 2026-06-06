@echo off
echo ========================================
echo    TAO BRANCH MOI
echo ========================================
echo.

cd /d "%~dp0"

echo Nhap ten branch (khong co dau cach):
echo Vi du: feature/add-reports
echo        fix/bug-stock
echo.
set /p branch_name="Ten branch: "

if "%branch_name%"=="" (
    echo Loi: Chua nhap ten branch!
    pause
    exit /b
)

echo.
echo [1/3] Chuyen ve main...
git checkout main

echo [2/3] Cap nhat code moi nhat...
git pull origin main

echo [3/3] Tao branch moi: %branch_name%
git checkout -b %branch_name%

echo.
echo ========================================
echo    THANH CONG!
echo    Branch: %branch_name%
echo ========================================
echo.
echo Bay gio ban co the:
echo 1. Viet code
echo 2. git add .
echo 3. git commit -m "feat: Mo ta"
echo 4. Chay push_and_pr.bat de tao PR
echo.
pause
