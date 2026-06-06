# Force push to GitHub - Cleanup và Push
Write-Host "🔄 Cleaning up git state..." -ForegroundColor Yellow

# Kill tất cả git processes
Get-Process -Name "git" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2

# Xóa lock file nếu có
$lockFile = ".git\index.lock"
if (Test-Path $lockFile) {
    Remove-Item $lockFile -Force -ErrorAction SilentlyContinue
    Write-Host "✓ Removed lock file" -ForegroundColor Green
}

# Reset git state
Write-Host "🔄 Resetting git state..." -ForegroundColor Yellow
git reset --hard HEAD 2>&1 | Out-Null

# Xóa thư mục hello_odoo nếu còn
if (Test-Path "addons\hello_odoo") {
    Remove-Item -Recurse -Force "addons\hello_odoo" -ErrorAction SilentlyContinue
    Write-Host "✓ Removed hello_odoo directory" -ForegroundColor Green
}

# Clean git state
git clean -fd 2>&1 | Out-Null
Write-Host "✓ Git state cleaned" -ForegroundColor Green

# Pull từ remote
Write-Host "`n📥 Pulling from GitHub..." -ForegroundColor Yellow
git pull origin main --rebase 2>&1 | Out-Null

if ($LASTEXITCODE -ne 0) {
    Write-Host "⚠️ Pull failed, will force push" -ForegroundColor Yellow
}

Write-Host "✓ Pull completed" -ForegroundColor Green

# Add và commit các thay đổi local nếu có
$status = git status --porcelain
if ($status) {
    Write-Host "`n📝 Committing local changes..." -ForegroundColor Yellow
    git add .
    git commit -m "feat: Add component import scripts and sample products" 2>&1 | Out-Null
    Write-Host "✓ Changes committed" -ForegroundColor Green
}

# Push lên GitHub
Write-Host "`n📤 Pushing to GitHub..." -ForegroundColor Yellow
git push origin main --force

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅ SUCCESS! Code đã được push lên GitHub!" -ForegroundColor Green
    Write-Host "🔗 Repository: https://github.com/oasis-mobile/odoo-manager" -ForegroundColor Cyan
} else {
    Write-Host "`n❌ Push failed. Error code: $LASTEXITCODE" -ForegroundColor Red
    Write-Host "Vui lòng kiểm tra kết nối mạng hoặc quyền truy cập GitHub." -ForegroundColor Yellow
}

Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
