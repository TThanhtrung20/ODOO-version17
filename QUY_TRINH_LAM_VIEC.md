# QUY TRÌNH LÀM VIỆC VỚI PULL REQUEST

## 🎯 Nguyên tắc chung:
- ❌ **KHÔNG BAO GIỜ** push trực tiếp lên branch `main`
- ✅ **LUÔN LUÔN** tạo branch mới cho mỗi tính năng
- ✅ **LUÔN LUÔN** tạo Pull Request để người kia review
- ✅ Chỉ merge vào `main` sau khi được approve

---

## 📋 Quy trình từng bước:

### 1️⃣ Bắt đầu làm việc mới:

```bash
# Cập nhật code mới nhất từ main
git checkout main
git pull origin main

# Tạo branch mới cho tính năng
git checkout -b feature/ten-tinh-nang

# Ví dụ:
git checkout -b feature/import-invoices
git checkout -b fix/bug-stock-calculation
git checkout -b feature/export-reports
```

### 2️⃣ Viết code và commit:

```bash
# Làm việc bình thường...
# Sửa file, thêm file...

# Commit code
git add .
git commit -m "feat: Mô tả tính năng"

# Ví dụ:
git commit -m "feat: Add invoice import from Excel"
git commit -m "fix: Fix stock calculation bug"
git commit -m "feat: Add PDF export for reports"
```

### 3️⃣ Push branch lên GitHub:

```bash
# Push branch mới lên GitHub
git push origin feature/ten-tinh-nang

# Ví dụ:
git push origin feature/import-invoices
```

### 4️⃣ Tạo Pull Request trên GitHub:

**Cách 1: Qua giao diện web**
1. Vào https://github.com/oasis-mobile/odoo-manager
2. GitHub sẽ hiện thông báo: **"Compare & pull request"** → Click vào
3. Điền thông tin:
   - **Title**: Tên tính năng (VD: "Add invoice import from Excel")
   - **Description**: Mô tả chi tiết:
     ```
     ## Thay đổi
     - Thêm script import hóa đơn từ Excel
     - Hỗ trợ format .xlsx và .xls
     
     ## Cách test
     1. Chạy script: python import_invoices.py
     2. Kiểm tra trong Odoo module Invoices
     
     ## Screenshot
     (Thêm ảnh nếu có)
     ```
   - **Reviewers**: Chọn người review (đồng nghiệp)
4. Click **"Create pull request"**

**Cách 2: Dùng GitHub CLI (gh)**
```bash
gh pr create --title "Add invoice import" --body "Thêm chức năng import hóa đơn"
```

### 5️⃣ Người kia review:

**Người review sẽ:**
1. Xem code changes trên GitHub
2. Comment nếu cần sửa: "Chỗ này nên dùng try-catch"
3. Request changes hoặc Approve

**Người tạo PR sẽ:**
1. Đọc comment
2. Sửa code theo góp ý
3. Commit và push thêm:
   ```bash
   git add .
   git commit -m "fix: Apply review feedback"
   git push origin feature/import-invoices
   ```
4. PR tự động cập nhật

### 6️⃣ Merge Pull Request:

Sau khi được approve:
1. Vào PR trên GitHub
2. Click **"Merge pull request"**
3. Click **"Confirm merge"**
4. Xóa branch (GitHub sẽ hỏi): Click **"Delete branch"**

### 7️⃣ Cập nhật code local:

```bash
# Về lại main
git checkout main

# Cập nhật code mới nhất (đã merge)
git pull origin main

# Xóa branch cũ local
git branch -d feature/import-invoices
```

---

## 📝 Quy tắc đặt tên branch:

```
feature/   → Tính năng mới (VD: feature/add-sms-notification)
fix/       → Sửa bug (VD: fix/login-error)
refactor/  → Cải thiện code (VD: refactor/optimize-queries)
docs/      → Cập nhật tài liệu (VD: docs/update-readme)
```

---

## 📝 Quy tắc commit message:

```
feat:     Tính năng mới (VD: feat: Add email integration)
fix:      Sửa bug (VD: fix: Fix stock calculation error)
refactor: Cải thiện code (VD: refactor: Optimize database queries)
docs:     Cập nhật docs (VD: docs: Update installation guide)
style:    Format code (VD: style: Fix indentation)
test:     Thêm tests (VD: test: Add unit tests for import)
```

---

## ⚠️ Xử lý Conflict:

Nếu có conflict khi merge:

```bash
# Cập nhật main mới nhất
git checkout main
git pull origin main

# Về branch của bạn
git checkout feature/your-feature

# Merge main vào branch
git merge main

# Giải quyết conflict trong editor
# Sau đó commit và push
git add .
git commit -m "fix: Resolve merge conflicts"
git push origin feature/your-feature
```

---

## 🎯 Ví dụ workflow hoàn chỉnh:

```bash
# 1. Tạo branch mới
git checkout main
git pull origin main
git checkout -b feature/add-reports

# 2. Viết code
# ... sửa files ...

# 3. Commit
git add .
git commit -m "feat: Add monthly sales report"

# 4. Push
git push origin feature/add-reports

# 5. Tạo PR trên GitHub
# (Qua web hoặc: gh pr create)

# 6. Đợi review → Được approve

# 7. Merge trên GitHub

# 8. Cleanup
git checkout main
git pull origin main
git branch -d feature/add-reports
```

---

## 🛠️ Scripts hỗ trợ:

### Script tạo branch nhanh:
```bash
# create_branch.bat
@echo off
set /p branch_name="Nhập tên branch (VD: feature/add-reports): "
git checkout main
git pull origin main
git checkout -b %branch_name%
echo Branch %branch_name% đã được tạo!
```

### Script push và tạo PR:
```bash
# push_and_pr.bat
@echo off
set /p commit_msg="Commit message: "
set /p pr_title="PR title: "
git add .
git commit -m "%commit_msg%"
git push origin HEAD
gh pr create --title "%pr_title%" --body "Auto-generated PR"
```

---

## 📚 Tham khảo:

- GitHub Flow: https://guides.github.com/introduction/flow/
- Pull Request Best Practices: https://docs.github.com/en/pull-requests

---

**Cập nhật lần cuối**: 2026-06-06
