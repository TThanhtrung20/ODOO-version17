# 🚀 Quy trình làm việc với Pull Request

> Hướng dẫn nhanh cho 2 người làm việc cùng repository

## 📁 Files hỗ trợ:

| File | Mô tả |
|------|-------|
| `create_branch.bat` | Tạo branch mới để làm việc |
| `push_and_pr.bat` | Push code và hướng dẫn tạo PR |
| `update_from_main.bat` | Cập nhật code mới nhất từ main |
| `QUY_TRINH_LAM_VIEC.md` | Hướng dẫn chi tiết đầy đủ |

## 🎯 Quy trình 3 bước:

### 1️⃣ Tạo branch mới
```bash
# Cách 1: Double-click file
create_branch.bat

# Cách 2: Thủ công
git checkout main
git pull origin main
git checkout -b feature/ten-tinh-nang
```

### 2️⃣ Viết code và push
```bash
# Viết code...
# Sau đó:

# Cách 1: Double-click file
push_and_pr.bat

# Cách 2: Thủ công
git add .
git commit -m "feat: Mo ta"
git push origin feature/ten-tinh-nang
```

### 3️⃣ Tạo Pull Request
1. Vào https://github.com/oasis-mobile/odoo-manager
2. Click **"Compare & pull request"**
3. Chọn người review
4. Click **"Create pull request"**

## ⚠️ Lưu ý quan trọng:

- ❌ **KHÔNG** push trực tiếp lên `main`
- ✅ **LUÔN** tạo branch mới
- ✅ **LUÔN** để người kia review trước khi merge

## 📚 Chi tiết đầy đủ:

Xem file `QUY_TRINH_LAM_VIEC.md` để biết thêm chi tiết!
