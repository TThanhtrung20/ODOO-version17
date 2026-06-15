# ⚡ HƯỚNG DẪN NHANH: TẠO LỆNH SẢN XUẤT

> Hướng dẫn đơn giản nhất để tạo Manufacturing Order với tính năng mới

---

## 🎯 TRƯỚC KHI BẮT ĐẦU

Đảm bảo bạn đã:
- ✅ Upgrade module **Smart Manufacturing** lên version **1.0.2**
- ✅ Có sản phẩm với BOM (Bill of Materials)
- ✅ BOM có linh kiện

---

## 🚀 3 BƯỚC ĐỂ TẠO LỆNH SẢN XUẤT

### Bước 1️⃣: Vào Manufacturing Orders

```
Manufacturing → Operations → Manufacturing Orders → Create
```

### Bước 2️⃣: Điền thông tin

| Trường | Giá trị | Ví dụ |
|--------|---------|-------|
| **Product** | Chọn sản phẩm cần sản xuất | Nhà vệ sinh di động - Cơ bản |
| **Quantity** | Số lượng cần sản xuất | 2 |
| **BOM** | Tự động chọn (hoặc chọn nếu có nhiều) | BOM: Nhà vệ sinh - Cơ bản |

### Bước 3️⃣: Xem Components

```
Scroll xuống → Tab "📦 Components (Linh kiện)"
```

**✅ Bạn sẽ thấy ngay:**
- Danh sách tất cả linh kiện cần dùng
- Số lượng từng linh kiện
- Tổng số linh kiện đã load

---

## 🎉 TÍNH NĂNG MỚI

### ⚡ Tự động load Components

**Không cần:**
- ❌ Confirm trước
- ❌ Chờ đợi
- ❌ Làm thêm bất kỳ bước nào

**Chỉ cần:**
- ✅ Chọn Product
- ✅ Chọn BOM
- ✅ Xem Components ngay!

---

## 📊 VÍ DỤ THỰC TÊ

### Tạo lệnh sản xuất 2 Nhà vệ sinh

```
┌─────────────────────────────────────────────┐
│ Manufacturing Order                         │
├─────────────────────────────────────────────┤
│ Product:   [Nhà vệ sinh di động - Cơ bản]  │
│ Quantity:  2                         Unit(s)│
│ BOM:       [BOM: Nhà vệ sinh - Cơ bản]     │
└─────────────────────────────────────────────┘

        ⬇️ Scroll xuống ⬇️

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
│ Ống nước             │ 10.0     │ 0.0       │
│ Van nước             │ 4.0      │ 0.0       │
└──────────────────────┴──────────┴───────────┘
```

**🎯 Giải thích:**
- Mỗi nhà vệ sinh cần: 1 cửa, 1 bồn cầu, 1 bồn nước, ...
- Sản xuất 2 cái → Số lượng linh kiện x2
- Khung sắt: 2 cái/nhà × 2 nhà = 4 cái
- Panel tường: 4 cái/nhà × 2 nhà = 8 cái

---

## 💡 MẸO HỮU ÍCH

### 1. Thay đổi số lượng sản xuất

```
1. Thay đổi "Quantity" từ 2 → 5
2. Components tự động tính lại!
3. Số lượng linh kiện × 2.5
```

### 2. Chọn BOM khác

```
1. Click vào trường "Bill of Material"
2. Chọn BOM khác (nếu có)
3. Components tự động load theo BOM mới!
```

### 3. Kiểm tra tồn kho trước khi Confirm

```
Tab "Components" → Cột "Reserved"
- 0.0 = Chưa reserve (chờ confirm)
- > 0 = Đã reserve (sau khi confirm)
```

### 4. Nếu thiếu linh kiện

```
1. Xem cột "To Consume" - Số lượng cần
2. Vào: Inventory → Products
3. Kiểm tra "Quantity On Hand"
4. Đặt mua nếu thiếu: Purchase → Orders → Create
```

---

## ❓ CÂU HỎI THƯỜNG GẶP

### Q1: Components không hiển thị?

**Kiểm tra:**
1. Product có BOM chưa?
   - `Manufacturing → Products → Bills of Materials`
2. BOM có linh kiện chưa?
   - Mở BOM → Tab "Components"
3. BOM có active không?
   - Đảm bảo không có dấu ❌ archived

### Q2: Số lượng linh kiện sai?

**Nguyên nhân:**
- BOM định nghĩa sai số lượng

**Sửa:**
1. Vào BOM của sản phẩm
2. Tab "Components"
3. Sửa "Quantity" của từng linh kiện
4. Save
5. Tạo MO mới → Components sẽ đúng

### Q3: Có thể sửa Components sau khi load không?

**Có thể!**
1. Tab "Components"
2. Click vào từng dòng
3. Sửa "To Consume"
4. Save

**Lưu ý:** Chỉ sửa khi đang **Draft**

### Q4: Confirm MO khi nào?

**Sau khi:**
1. ✅ Kiểm tra Components đầy đủ
2. ✅ Đảm bảo đủ linh kiện trong kho
3. ✅ Xác nhận số lượng chính xác

**Thì:**
- Click nút **"Confirm"**
- Hệ thống sẽ reserve linh kiện

---

## 🔄 QUY TRÌNH HOÀN CHỈNH

```
1. Create MO
   ↓
2. Chọn Product + BOM
   ↓
3. ✅ XEM COMPONENTS (TỰ ĐỘNG)
   ↓
4. Kiểm tra tồn kho
   ↓
   └─→ Thiếu? → Đặt mua → Chờ nhập kho
   └─→ Đủ? → Continue
   ↓
5. Confirm MO
   ↓
6. Start Production
   ↓
7. Produce (hoàn thành)
   ↓
8. ✅ Thành phẩm vào kho
```

---

## 🆚 SO SÁNH CÁCH CŨ VS MỚI

| | Cách cũ | Cách mới ⭐ |
|---|---------|------------|
| **Bước 1** | Tạo MO | Tạo MO |
| **Bước 2** | Chọn Product | Chọn Product |
| **Bước 3** | ❌ Không thấy Components | ✅ Thấy Components ngay! |
| **Bước 4** | Confirm MO | ⭐ Không cần confirm |
| **Bước 5** | Mới thấy Components | - |
| **Tổng thời gian** | ~2 phút | ~30 giây |

---

## 📱 SHORTCUTS HỮU ÍCH

| Phím tắt | Chức năng |
|----------|-----------|
| `Alt + C` | Confirm MO |
| `Ctrl + S` | Save |
| `Ctrl + K` | Command palette |
| `Ctrl + F` | Search |

---

## 🎓 VIDEO HƯỚNG DẪN

_(Coming soon...)_

---

## 💬 CẦN TRỢ GIÚP?

### Option 1: Check Documentation
- 📖 Xem file: `HUONG_DAN_DAT_LENH_SAN_XUAT.md` (chi tiết hơn)
- 📖 Xem file: `UPGRADE_SMART_MANUFACTURING.md` (troubleshooting)

### Option 2: Enable Debug Mode
```
URL: http://localhost:8069/web?debug=1
Xem console log để tìm lỗi
```

### Option 3: Check Odoo Log
```bash
tail -f /var/log/odoo/odoo.log
```

---

## ✅ CHECKLIST

Trước khi tạo MO, đảm bảo:
- [ ] Đã upgrade Smart Manufacturing v1.0.2
- [ ] Sản phẩm có BOM
- [ ] BOM có linh kiện
- [ ] BOM đang active
- [ ] Đã login với quyền phù hợp

Sau khi tạo MO:
- [ ] Components hiển thị trong tab 📦
- [ ] Số lượng linh kiện chính xác
- [ ] Đã kiểm tra tồn kho
- [ ] Ready để Confirm

---

**Cập nhật:** 2026-06-06  
**Version:** Smart Manufacturing v1.0.2
