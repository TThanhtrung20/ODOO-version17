# 🧪 Test Chức Năng Đặt Lệnh Sản Xuất

## 📋 Mô tả

Script test đầy đủ quy trình đặt lệnh sản xuất (Manufacturing Order) trong Odoo:

1. ✅ Kiểm tra sản phẩm và BOM (Bill of Materials)
2. ✅ Tạo lệnh sản xuất (Manufacturing Order)
3. ✅ Tạo phiếu xuất linh kiện (Component Issue)
4. ✅ Kiểm tra tồn kho và đề xuất mua hàng
5. ✅ Xác nhận lệnh sản xuất

## 🚀 Cách chạy

### Cách 1: Chạy trực tiếp
```bash
python test_production_order.py
```

### Cách 2: Với biến môi trường tùy chỉnh
```bash
# Windows CMD
set ODOO_HOST=localhost
set ODOO_PORT=8069
set ODOO_DB=odoo17
set ODOO_USER=admin
set ODOO_PASSWORD=admin
python test_production_order.py

# Windows PowerShell
$env:ODOO_HOST="localhost"
$env:ODOO_PORT="8069"
$env:ODOO_DB="odoo17"
$env:ODOO_USER="admin"
$env:ODOO_PASSWORD="admin"
python test_production_order.py
```

## 📊 Kết quả test

### Test 1: Kiểm tra sản phẩm và BOM
```
📦 Tìm thấy 3 sản phẩm:

   ID: 123
   Tên: Nhà vệ sinh di động đơn - Phiên bản cơ bản
   Giá: 25,000,000 VND
   Tồn kho: 0
   Số linh kiện trong BOM: 15
   📋 Chi tiết BOM:
      - Cửa nhà vệ sinh: 1.0 Cái
      - Bồn cầu: 1.0 Cái
      - Bồn nước: 1.0 Cái
      ...
```

### Test 2: Tạo lệnh sản xuất
```
✓ Đã tạo Manufacturing Order:
   ID: 45
   Tên: MO/00045
   Trạng thái: draft
   Sản phẩm: Nhà vệ sinh di động đơn - Phiên bản cơ bản
   Số lượng: 2.0 Unit(s)
```

### Test 3: Tạo phiếu xuất linh kiện
```
✓ Đã tạo phiếu xuất linh kiện:
   ID: 12
   Tên: CI/00012
   Trạng thái: draft
   Loại: production
   Manufacturing Order: MO/00045

   📦 Danh sách linh kiện cần xuất (15 items):
      - Cửa nhà vệ sinh
        Số lượng cần: 2.0 Cái
        Tồn kho: 5.0 Cái
      - Bồn cầu
        Số lượng cần: 2.0 Cái
        Tồn kho: 0.0 Cái
        ⚠️  THIẾU: 2.0 Cái
```

### Test 4: Kiểm tra tồn kho
```
📊 Phân tích tồn kho:

✓ Đủ linh kiện: 10/15
⚠️  Thiếu linh kiện: 5/15

❌ DANH SÁCH LINH KIỆN THIẾU:

1. Bồn cầu
   Cần: 2.0 Cái
   Có: 0.0 Cái
   Thiếu: 2.0 Cái
   Giá: 500,000 VND/Cái
   Tổng tiền cần mua: 1,000,000 VND

2. Bồn nước
   Cần: 2.0 Cái
   Có: 1.0 Cái
   Thiếu: 1.0 Cái
   Giá: 300,000 VND/Cái
   Tổng tiền cần mua: 300,000 VND

💰 TỔNG CHI PHÍ MUA LINH KIỆN THIẾU: 1,300,000 VND

💡 ĐỀ XUẤT:
   1. Tạo Purchase Request để mua linh kiện thiếu
   2. Hoặc điều chuyển từ kho khác (nếu có)
   3. Hoặc giảm số lượng sản xuất
```

### Test 5: Xác nhận lệnh sản xuất
```
✓ Đã xác nhận!
   Trạng thái mới: confirmed
```

## 📋 Yêu cầu trước khi chạy

1. **Odoo đang chạy** và có thể truy cập
2. **Database đã có dữ liệu:**
   - Sản phẩm (đã tạo từ `create_sample_products.py`)
   - Linh kiện (đã import từ Excel)
   - BOM đã được cấu hình
3. **Module đã cài đặt:**
   - `mrp` (Manufacturing)
   - `smart_inventory`
   - `smart_manufacturing`

## 🔧 Cấu hình

Chỉnh sửa các biến ở đầu file `test_production_order.py`:

```python
ODOO_HOST = "localhost"      # IP/domain của Odoo
ODOO_PORT = 8069             # Port Odoo
ODOO_DB = "odoo17"           # Tên database
ODOO_USER = "admin"          # Username
ODOO_PASSWORD = "admin"      # Password
```

## 🎯 Mục đích test

Test này giúp kiểm tra:
- ✅ Quy trình tạo lệnh sản xuất có hoạt động không
- ✅ BOM (Bill of Materials) đã được cấu hình đúng chưa
- ✅ Phiếu xuất linh kiện tự động được tạo từ BOM
- ✅ Hệ thống kiểm tra tồn kho chính xác
- ✅ Đề xuất mua hàng khi thiếu linh kiện

## 🐛 Xử lý lỗi

### Lỗi: "Không tìm thấy sản phẩm"
→ Chạy `create_sample_products.py` để tạo sản phẩm mẫu

### Lỗi: "Không có linh kiện trong phiếu xuất"
→ Sản phẩm chưa có BOM, cần cấu hình BOM trong Odoo

### Lỗi: "Không tìm thấy picking type"
→ Module MRP chưa được cài đặt hoặc chưa cấu hình

### Lỗi kết nối Odoo
→ Kiểm tra:
- Odoo đang chạy: `docker ps` hoặc kiểm tra service
- Port đúng: mặc định 8069
- Database tồn tại: `ODOO_DB=odoo17`
- Username/password đúng

## 📚 Tham khảo

- [Odoo MRP Documentation](https://www.odoo.com/documentation/17.0/applications/inventory_and_mrp/manufacturing.html)
- [Smart Manufacturing Module](./addons/smart_manufacturing/)
- [Smart Inventory Module](./addons/smart_inventory/)

## 🔗 Workflow đầy đủ

```
1. Nhận đơn hàng
   ↓
2. Tạo Manufacturing Order (script này)
   ↓
3. Kiểm tra BOM và tồn kho
   ↓
4. Nếu thiếu linh kiện → Tạo Purchase Request
   ↓
5. Nhận linh kiện về kho
   ↓
6. Xuất linh kiện cho sản xuất (Component Issue)
   ↓
7. Bắt đầu sản xuất
   ↓
8. Hoàn thành sản xuất
   ↓
9. Nhập thành phẩm vào kho
   ↓
10. Giao hàng cho khách
```

---

**Cập nhật lần cuối**: 2026-06-06
