# Script tự động push lên GitHub
Write-Host "🔄 Đang xử lý Git conflicts..." -ForegroundColor Yellow

# Reset về trạng thái ban đầu
git reset --hard HEAD 2>$null

# Xóa thư mục gây lỗi nếu có
if (Test-Path "addons\hello_odoo") {
    Remove-Item -Recurse -Force "addons\hello_odoo" -ErrorAction SilentlyContinue
}

Write-Host "✓ Đã reset" -ForegroundColor Green

# Pull từ remote với rebase
Write-Host "📥 Đang pull từ GitHub..." -ForegroundColor Yellow
git pull origin main --rebase --force

Write-Host "✓ Đã pull" -ForegroundColor Green

# Push lên GitHub
Write-Host "📤 Đang push lên GitHub..." -ForegroundColor Yellow
git push origin main --force

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n✅ THÀNH CÔNG! Code đã được push lên GitHub!" -ForegroundColor Green
    Write-Host "🔗 Repository: https://github.com/oasis-mobile/odoo-manager" -ForegroundColor Cyan
} else {
    Write-Host "`n❌ Lỗi khi push! Vui lòng kiểm tra kết nối mạng." -ForegroundColor Red
}

Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
