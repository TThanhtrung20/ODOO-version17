# 🧪 Hướng Dẫn Test Chức Năng Hệ Thống

## 📋 Danh sách test scripts

| Script | Chức năng | Mô tả |
|--------|-----------|-------|
| `test_production_order.py` | Đặt lệnh sản xuất | Test quy trình tạo Manufacturing Order và xuất linh kiện |
| `verify_data.py` | Kiểm tra dữ liệu | Xác minh dữ liệu import từ Excel chính xác |
| `import_components.py` | Import linh kiện | Import 270 linh kiện từ 6 files Excel |
| `import_all_from_stock.py` | Import tồn kho | Import linh kiện từ file tồn kho |
| `create_sample_products.py` | Tạo sản phẩm mẫu | Tạo 3 sản phẩm với BOM đầy đủ |

## 🚀 Cài đặt thư viện

### Cách 1: Chạy batch file (Đơn giản)
```bash
install_test_deps.bat
```

### Cách 2: Cài đặt thủ công
```bash
pip install odoorpc openpyxl
```

### Cách 3: Từ requirements file
```bash
pip install -r requirements_test.txt
```

## 📊 Test 1: Đặt Lệnh Sản Xuất

### Mục đích
Test quy trình đầy đủ từ tạo lệnh sản xuất đến kiểm tra tồn kho linh kiện.

### Cách chạy
```bash
python test_production_order.py
```

### Kết quả mong đợi
```
=================================================================
TEST 1: KIỂM TRA SẢN PHẨM VÀ BOM
=================================================================

📦 Tìm thấy 3 sản phẩm:
   - Nhà vệ sinh di động đơn - Phiên bản cơ bản (15 linh kiện)
   - Nhà vệ sinh di động đơn - Phiên bản cao cấp (19 linh kiện)
   - Xe kéo chở nhà vệ sinh (13 linh kiện)

=================================================================
TEST 2: TẠO LỆNH SẢN XUẤT
=================================================================

✓ Đã tạo Manufacturing Order:
   ID: 45
   Tên: MO/00045
   Sản phẩm: Nhà vệ sinh di động đơn - Phiên bản cơ bản
   Số lượng: 2 Unit(s)

=================================================================
TEST 3: TẠO PHIẾU XUẤT LINH KIỆN
=================================================================

✓ Đã tạo phiếu xuất linh kiện với 15 items

=================================================================
TEST 4: KIỂM TRA TỒN KHO
=================================================================

📊 Phân tích tồn kho:
✓ Đủ linh kiện: 10/15
⚠️  Thiếu linh kiện: 5/15

💰 TỔNG CHI PHÍ MUA LINH KIỆN THIẾU: 1,300,000 VND

=================================================================
TEST 5: XÁC NHẬN LỆNH SẢN XUẤT
=================================================================

✓ Đã xác nhận Manufacturing Order
```

### Chi tiết test
Xem file `TEST_PRODUCTION_ORDER.md`

## ✅ Test 2: Kiểm Tra Dữ Liệu Import

### Mục đích
Xác minh dữ liệu import từ Excel khớp 100% với dữ liệu trong Odoo.

### Cách chạy
```bash
python verify_data.py
```

### Kết quả mong đợi
```
✅ KẾT QUẢ KIỂM TRA:
   - Tổng số linh kiện: 169
   - Khớp đúng: 169 (100%)
   - Sai lệch: 0
   - Thiếu: 0
```

## 📦 Test 3: Import Linh Kiện

### Import từ 6 files Excel
```bash
python import_components.py
```

Kết quả: 270 linh kiện được import

### Import từ file tồn kho
```bash
python import_all_from_stock.py
```

Kết quả: 144 linh kiện mới + 25 cập nhật = 169 linh kiện

## 🏭 Test 4: Tạo Sản Phẩm Mẫu

### Tạo sản phẩm với BOM
```bash
python create_sample_products.py
```

Kết quả:
- 3 sản phẩm
- Mỗi sản phẩm có 13-19 linh kiện trong BOM

## 🔧 Cấu hình Odoo

Tất cả scripts sử dụng các biến môi trường sau:

```bash
ODOO_HOST=localhost        # Mặc định: localhost
ODOO_PORT=8069            # Mặc định: 8069
ODOO_DB=odoo17            # Mặc định: odoo17
ODOO_USER=admin           # Mặc định: admin
ODOO_PASSWORD=admin       # Mặc định: admin
```

### Thay đổi cấu hình (Windows)

**CMD:**
```cmd
set ODOO_HOST=192.168.1.100
set ODOO_PORT=8069
python test_production_order.py
```

**PowerShell:**
```powershell
$env:ODOO_HOST="192.168.1.100"
$env:ODOO_PORT="8069"
python test_production_order.py
```

## 📋 Checklist trước khi test

- [ ] Odoo đang chạy (`docker ps` hoặc check service)
- [ ] Database tồn tại và có dữ liệu
- [ ] Đã cài đặt modules:
  - [ ] `mrp` (Manufacturing)
  - [ ] `smart_inventory`
  - [ ] `smart_manufacturing`
  - [ ] `smart_procurement`
- [ ] Đã import linh kiện từ Excel
- [ ] Đã tạo sản phẩm mẫu với BOM
- [ ] Đã cài đặt thư viện Python: `odoorpc`, `openpyxl`

## 🐛 Xử lý lỗi thường gặp

### 1. ModuleNotFoundError: No module named 'odoorpc'
**Giải pháp:**
```bash
pip install odoorpc
```

### 2. Connection refused / Cannot connect to Odoo
**Kiểm tra:**
- Odoo đang chạy: `docker ps`
- Port đúng: mặc định 8069
- Firewall không chặn

### 3. Login failed
**Kiểm tra:**
- Database tên đúng
- Username/password đúng
- User có quyền truy cập

### 4. No products found
**Giải pháp:**
```bash
python create_sample_products.py
```

### 5. No components found
**Giải pháp:**
```bash
python import_components.py
python import_all_from_stock.py
```

## 📊 Workflow test hoàn chỉnh

```
1. Cài đặt thư viện
   ↓
2. Import linh kiện từ Excel
   ↓
3. Tạo sản phẩm mẫu với BOM
   ↓
4. Kiểm tra dữ liệu import
   ↓
5. Test đặt lệnh sản xuất
   ↓
6. Kiểm tra tồn kho và đề xuất mua hàng
```

## 🔗 Tài liệu liên quan

- [QUY_TRINH_LAM_VIEC.md](./QUY_TRINH_LAM_VIEC.md) - Quy trình làm việc với Git
- [TEST_PRODUCTION_ORDER.md](./TEST_PRODUCTION_ORDER.md) - Chi tiết test sản xuất
- [HUONG_DAN_SU_DUNG.md](./HUONG_DAN_SU_DUNG.md) - Hướng dẫn sử dụng hệ thống

## 💡 Tips

- Chạy test trong môi trường development, không test trên production
- Backup database trước khi chạy test
- Xem log trong Odoo để debug: Settings → Technical → Logging
- Sử dụng Odoo debug mode: thêm `?debug=1` vào URL

---

**Cập nhật lần cuối**: 2026-06-06
