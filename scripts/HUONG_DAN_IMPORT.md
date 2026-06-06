# 📊 HƯỚNG DẪN IMPORT LINH KIỆN TỪ EXCEL

## 🎯 MỤC ĐÍCH

Script tự động import dữ liệu từ 6 file Excel vào Odoo Smart Inventory:
- Phụ kiện
- Nước
- Nội thất
- Điện
- Khung xe
- Khung nhà

---

## 📋 YÊU CẦU

### 1. Cài đặt Python (nếu chưa có)

Tải từ: https://www.python.org/downloads/

Hoặc:
```bash
winget install Python.Python.3.11
```

### 2. Cài đặt thư viện cần thiết

Mở **Command Prompt** và chạy:

```bash
pip install openpyxl
```

---

## 🚀 CÁCH CHẠY SCRIPT

### **Bước 1: Mở Command Prompt**

Nhấn **Windows + R** → Gõ `cmd` → Enter

### **Bước 2: Di chuyển đến thư mục scripts**

```bash
cd "c:\Users\TRUNG PC\OneDrive\Máy tính\demo\odoo-manager\scripts"
```

### **Bước 3: Chạy script**

```bash
python import_excel_components.py
```

---

## ✅ KẾT QUẢ MONG ĐỢI

```
================================================================================
🚀 SCRIPT IMPORT LINH KIỆN TỪ EXCEL VÀO ODOO
================================================================================
✅ Kết nối Odoo thành công! User ID: 2
📦 Sử dụng kho ID: 1

📂 Xử lý file: Phụ kiện (Phu kien.xlsx)
  📁 Danh mục 'Phụ kiện' đã tồn tại (ID: 1)
  📊 Đọc được 10 linh kiện
    ✅ Tạo 'Gạo nếp từ 1,3tr' (ID: 1)
    ✅ Tạo 'Gỗ đá-500x180' (ID: 2)
    ...

📂 Xử lý file: Nước (Nuoc.xlsx)
  ✅ Tạo danh mục 'Nước' thành công (ID: 2)
  📊 Đọc được 8 linh kiện
    ✅ Tạo 'Vòi sen' (ID: 11)
    ...

================================================================================
✅ HOÀN TẤT IMPORT!
📊 Tổng kết:
  - Tạo mới: 50 linh kiện
  - Bỏ qua: 2 linh kiện
================================================================================
```

---

## 🔧 XỬ LÝ LỖI

### **Lỗi: `ModuleNotFoundError: No module named 'openpyxl'`**

**Nguyên nhân:** Chưa cài thư viện openpyxl

**Giải pháp:**
```bash
pip install openpyxl
```

---

### **Lỗi: `❌ Đăng nhập thất bại!`**

**Nguyên nhân:** Sai username/password hoặc Odoo chưa chạy

**Giải pháp:**
1. Kiểm tra Odoo đang chạy: http://localhost:8069
2. Kiểm tra username/password trong script
3. Đảm bảo database `odoo_tutorial` đã tạo

---

### **Lỗi: File không tồn tại**

**Nguyên nhân:** Đường dẫn file Excel sai

**Giải pháp:** Sửa đường dẫn trong script (dòng 17-24):

```python
BASE_PATH = Path(r"c:\Users\TRUNG PC\OneDrive\Máy tính\demo")
```

---

## 📊 KIỂM TRA SAU KHI IMPORT

### 1. Vào Odoo:
```
Menu → Kho thông minh → Products → Components
```

### 2. Xem danh sách linh kiện đã import

### 3. Kiểm tra danh mục:
```
Menu → Kho thông minh → Products → Component Categories
```

Sẽ thấy các danh mục:
- Phụ kiện
- Nước
- Nội thất
- Điện
- Khung xe
- Khung nhà

---

## 🎯 CHẠY LẠI SCRIPT

Script có thể chạy nhiều lần. Linh kiện trùng tên sẽ **tự động bỏ qua**.

---

## 📝 CHỈNH SỬA CẤU HÌNH

Mở file `import_excel_components.py` và sửa:

```python
# Dòng 10-13: Thông tin Odoo
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_tutorial"
ODOO_USERNAME = "admin@example.com"
ODOO_PASSWORD = "admin123"

# Dòng 17: Đường dẫn thư mục chứa Excel
BASE_PATH = Path(r"c:\Users\TRUNG PC\OneDrive\Máy tính\demo")
```

---

## ⚠️ LƯU Ý

1. **Backup database trước khi import** (nếu có dữ liệu quan trọng)
2. Script chỉ **TẠO MỚI**, không **CẬP NHẬT** linh kiện đã có
3. Đảm bảo Odoo đang chạy trước khi chạy script
4. Nếu import lỗi, xóa linh kiện và chạy lại

---

## 📞 HỖ TRỢ

Nếu gặp lỗi, kiểm tra:
1. Python đã cài chưa: `python --version`
2. openpyxl đã cài chưa: `pip list | findstr openpyxl`
3. Odoo đang chạy: http://localhost:8069
4. Đường dẫn file Excel đúng chưa

---

*Script tạo bởi: Kiro AI Assistant*  
*Ngày tạo: 06/06/2026*
