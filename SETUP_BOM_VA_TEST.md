# 🚀 SETUP BOM VÀ TEST AUTO-LOAD COMPONENTS

> Hướng dẫn từng bước để tạo BOM và test tính năng

---

## 📋 TÓM TẮT

Để fix vấn đề **components không tự động hiện**, bạn cần:

1. ✅ Tạo BOM (Bill of Materials) chuẩn Odoo MRP
2. ✅ Upgrade module smart_manufacturing lên v1.0.2  
3. ✅ Test tạo Manufacturing Order

---

## ⚡ QUICK START (3 BƯỚC)

### Bước 1: Tạo BOM mẫu

```bash
python create_mrp_bom.py
```

**Kết quả:**
- ✅ Tạo 8 linh kiện (cửa, bồn cầu, khung sắt, ...)
- ✅ Tạo sản phẩm "Nhà vệ sinh di động - Cơ bản"
- ✅ Tạo BOM với 8 linh kiện
- ✅ Tạo MO để test

### Bước 2: Upgrade module

```bash
# Via UI (Khuyến nghị)
Apps → Smart Manufacturing → Upgrade

# Via CLI
odoo-bin -d odoo -u smart_manufacturing
```

### Bước 3: Test

```bash
python test_auto_load_components.py
```

**Hoặc test manual:**
```
1. Manufacturing → Manufacturing Orders → Create
2. Product: Nhà vệ sinh di động - Cơ bản
3. Quantity: 2
4. Scroll xuống tab "📦 Components (Linh kiện)"
5. ✅ Phải thấy 8 linh kiện!
```

---

## 📊 CHI TIẾT TỪNG BƯỚC

### Bước 1: Check BOM hiện tại

**Kiểm tra xem đã có BOM chưa:**

```
Manufacturing → Products → Bills of Materials
```

**Nếu chưa có BOM nào:**
```bash
# Chạy script để tạo BOM mẫu
python create_mrp_bom.py
```

**Nếu đã có BOM:**
```
1. Kiểm tra BOM có linh kiện không
2. Mở BOM → Tab "Components"
3. Đảm bảo có ít nhất 1 component
4. Đảm bảo BOM đang Active (không có dấu ❌)
```

---

### Bước 2: Backup Database (QUAN TRỌNG!)

**Trước khi upgrade, PHẢI backup:**

```bash
pg_dump -U odoo odoo > backup_$(date +%Y%m%d).sql
```

---

### Bước 3: Upgrade Module

#### Option A: Via Odoo UI (Khuyến nghị)

```
1. Đăng nhập Odoo với admin
2. Apps
3. Remove filter "Apps" → Select "All"
4. Search: "Smart Manufacturing"
5. Click module → Click "Upgrade"
6. Đợi 10-30 giây
7. Refresh browser (F5)
```

#### Option B: Via Command Line

```bash
# Stop Odoo
sudo systemctl stop odoo

# Upgrade
/path/to/odoo-bin -c /path/to/odoo.conf -d odoo -u smart_manufacturing

# Start Odoo
sudo systemctl start odoo
```

---

### Bước 4: Verify Upgrade

**Check version:**
```
Apps → Smart Manufacturing → Version = 1.0.2
```

**Check views:**
```
1. Manufacturing → Manufacturing Orders → Create
2. Kiểm tra có thông báo helper không
3. Kiểm tra tab "Components" có icon 📦 không
```

---

### Bước 5: Test với Script

```bash
python test_auto_load_components.py
```

**Expected output:**
```
✅ TEST THÀNH CÔNG!
📊 Tổng kết:
   • Tạo được 2 Manufacturing Orders
   • Components tự động load từ BOM
   • Số lượng tính toán đúng theo product_qty
```

---

### Bước 6: Test Manual trên UI

```
1. Manufacturing → Operations → Manufacturing Orders
2. Click "Create"
3. Product: [Chọn sản phẩm có BOM]
4. Quantity: 2
5. BOM: [Tự động chọn hoặc chọn nếu có nhiều]
6. Scroll xuống tab "📦 Components (Linh kiện)"
```

**✅ KẾT QUẢ MONG ĐỢI:**

```
┌─────────────────────────────────────────────┐
│ 📦 Components (Linh kiện)                   │
├─────────────────────────────────────────────┤
│ ✅ Đã load được 8 linh kiện                 │
├──────────────────────┬──────────┬───────────┤
│ Component            │To Consume│ Reserved  │
├──────────────────────┼──────────┼───────────┤
│ Cửa nhà vệ sinh      │ 2.0      │ 0.0       │
│ Bồn cầu              │ 2.0      │ 0.0       │
│ Bồn nước             │ 2.0      │ 0.0       │
│ Bồn rửa tay          │ 2.0      │ 0.0       │
│ Khung sắt chính      │ 4.0      │ 0.0       │
│ Panel tường          │ 8.0      │ 0.0       │
│ Ống nước Φ20         │ 10.0     │ 0.0       │
│ Van nước             │ 4.0      │ 0.0       │
└──────────────────────┴──────────┴───────────┘
```

---

## 🐛 TROUBLESHOOTING

### Issue 1: Script tạo BOM lỗi

**Lỗi:** `Module odoolib not found`

**Fix:**
```bash
pip install odoolib
# hoặc
pip install OdooRPC
```

**Lỗi:** `Authentication failed`

**Fix:**
```python
# Sửa trong file create_mrp_bom.py
ODOO_DB = "odoo"  # Tên database của bạn
ODOO_USERNAME = "admin"
ODOO_PASSWORD = "admin"  # Password của bạn
```

---

### Issue 2: Components không load sau upgrade

**Nguyên nhân:**
1. BOM không có linh kiện
2. Browser cache
3. Module chưa upgrade đúng

**Fix:**

**Step 1: Clear cache**
```
Ctrl + Shift + R (Windows/Linux)
Cmd + Shift + R (Mac)
```

**Step 2: Check BOM**
```
Manufacturing → Products → Bills of Materials
→ Mở BOM
→ Tab "Components"
→ Phải có ít nhất 1 component
```

**Step 3: Re-upgrade**
```bash
odoo-bin -d odoo -u smart_manufacturing --stop-after-init
sudo systemctl restart odoo
```

**Step 4: Enable debug**
```
URL: http://localhost:8069/web?debug=1
Check console log
```

---

### Issue 3: BOM đã có nhưng không dùng được

**Triệu chứng:**
- Có BOM nhưng không thấy trong Manufacturing Order
- Chọn Product nhưng BOM field rỗng

**Fix:**

**Check 1: BOM type**
```
Mở BOM → Tab "Miscellaneous"
→ BOM Type = "Manufacture this product"
→ Không phải "Kit"
```

**Check 2: Product đúng không**
```
BOM → Tab "General Information"
→ Product = Sản phẩm bạn muốn sản xuất
→ Hoặc Product Variant = (blank) để apply cho all variants
```

**Check 3: BOM Active**
```
BOM phải không có dấu ❌ archived
Nếu có → Click "Unarchive"
```

---

## 📋 CHECKLIST ĐẦY ĐỦ

### Pre-setup
- [ ] Đã cài Odoo
- [ ] Đã cài module `mrp` (Manufacturing)
- [ ] Đã cài module `smart_manufacturing`
- [ ] Có quyền admin
- [ ] Có Python và pip

### Setup BOM
- [ ] Chạy `python create_mrp_bom.py`
- [ ] Verify sản phẩm đã tạo
- [ ] Verify BOM đã tạo
- [ ] Verify components trong BOM

### Upgrade
- [ ] Backup database
- [ ] Upgrade module lên v1.0.2
- [ ] Verify version = 1.0.2
- [ ] Check view có icon 📦

### Testing
- [ ] Chạy `python test_auto_load_components.py`
- [ ] Test passed
- [ ] Test manual trên UI
- [ ] Components tự động load
- [ ] Số lượng đúng

### Done
- [ ] ✅ Components auto-load hoạt động!
- [ ] ✅ Users có thể sử dụng
- [ ] ✅ Document đã update

---

## 📁 FILES CẦN DÙNG

| File | Mục đích |
|------|----------|
| `create_mrp_bom.py` | ⭐ Tạo BOM mẫu để test |
| `test_auto_load_components.py` | Test tính năng |
| `SETUP_BOM_VA_TEST.md` | File này |
| `NEXT_STEPS.md` | Hướng dẫn deploy |
| `README_AUTO_LOAD_COMPONENTS.md` | Tổng quan |

---

## 🎯 TÓM TẮT NHANH

```bash
# 1. Tạo BOM
python create_mrp_bom.py

# 2. Backup
pg_dump -U odoo odoo > backup.sql

# 3. Upgrade
Apps → Smart Manufacturing → Upgrade

# 4. Test
python test_auto_load_components.py

# 5. Done! ✅
```

---

## 💬 CẦN GIÚP ĐỠ?

**Nếu vẫn gặp vấn đề:**

1. Check log:
   ```bash
   tail -f /var/log/odoo/odoo.log
   ```

2. Enable debug mode:
   ```
   ?debug=1 in URL
   ```

3. Đọc troubleshooting:
   - `UPGRADE_SMART_MANUFACTURING.md`
   - `FIX_AUTO_LOAD_COMPONENTS_SUMMARY.md`

---

**Cập nhật:** 2026-06-06  
**Status:** ✅ READY TO USE
