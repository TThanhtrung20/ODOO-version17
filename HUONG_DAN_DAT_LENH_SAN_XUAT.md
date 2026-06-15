# 🏭 HƯỚNG DẪN ĐẶT LỆNH SẢN XUẤT SẢN PHẨM

> Hướng dẫn từng bước tạo Manufacturing Order (Lệnh sản xuất) trong Odoo

---

## 📋 CHUẨN BỊ

Trước khi đặt lệnh sản xuất, bạn cần có:
- ✅ Sản phẩm đã được tạo
- ✅ BOM (Bill of Materials) - Danh sách linh kiện của sản phẩm
- ✅ Linh kiện có sẵn trong kho (hoặc đặt mua)

---

## 🎯 CÁCH 1: TẠO LỆNH SẢN XUẤT TỪ MENU MRP

### Bước 1: Vào module Manufacturing

```
1. Mở Odoo: http://localhost:8069
2. Đăng nhập bằng tài khoản admin
3. Click vào menu "Manufacturing" (biểu tượng bánh răng/công xưởng)
```

📍 **Menu → Manufacturing**

### Bước 2: Tạo Manufacturing Order mới

```
1. Click "Operations" → "Manufacturing Orders"
2. Click nút "Create" (màu tím/xanh ở góc trên bên trái)
```

📍 **Manufacturing → Operations → Manufacturing Orders → Create**

### Bước 3: Điền thông tin lệnh sản xuất

**Thông tin bắt buộc:**

| Trường | Giá trị | Ghi chú |
|--------|---------|---------|
| **Product** | Chọn sản phẩm | VD: "Nhà vệ sinh di động đơn - Cơ bản" |
| **Quantity** | Nhập số lượng | VD: 2 (sản xuất 2 cái) |
| **Bill of Material** | Tự động chọn | Nếu sản phẩm có nhiều BOM, chọn BOM phù hợp |

**Thông tin tùy chọn:**

| Trường | Giá trị |
|--------|---------|
| **Scheduled Date** | Ngày dự kiến hoàn thành |
| **Source Document** | Mã đơn hàng (nếu có) |
| **Responsible** | Người chịu trách nhiệm |

```
┌─────────────────────────────────────────────────┐
│ Manufacturing Order                             │
├─────────────────────────────────────────────────┤
│ Product:          [Nhà vệ sinh di động - Cơ bản]│
│ Quantity:         [2]                    Unit(s)│
│ Bill of Material: [BOM: Nhà vệ sinh - Cơ bản]  │
│ Scheduled Date:   [07/02/2026]                  │
│ Responsible:      [Admin]                       │
└─────────────────────────────────────────────────┘
```

### Bước 4: Xem danh sách linh kiện cần dùng

Sau khi chọn sản phẩm và số lượng:

```
1. Scroll xuống tab "Components"
2. Xem danh sách linh kiện được tự động load từ BOM
3. Kiểm tra số lượng từng linh kiện
```

**Tab "Components" sẽ hiển thị:**
```
┌────────────────────────────────────────────────────────────┐
│ Components                                                 │
├──────────────────────┬──────────┬───────────┬─────────────┤
│ Component            │ To Consume│ Reserved │ Consumed   │
├──────────────────────┼──────────┼───────────┼─────────────┤
│ Cửa nhà vệ sinh      │ 2.0      │ 0.0       │ 0.0        │
│ Bồn cầu              │ 2.0      │ 0.0       │ 0.0        │
│ Bồn nước             │ 2.0      │ 0.0       │ 0.0        │
│ Bồn rửa tay          │ 2.0      │ 0.0       │ 0.0        │
│ Khung sắt chính      │ 4.0      │ 0.0       │ 0.0        │
│ ...                  │ ...      │ ...       │ ...        │
└──────────────────────┴──────────┴───────────┴─────────────┘
```

### Bước 5: Kiểm tra tồn kho

```
1. Click từng linh kiện để xem tồn kho
2. Hoặc vào: Inventory → Products → Components
3. Kiểm tra cột "Quantity On Hand"
```

**Nếu THIẾU linh kiện:**
- ⚠️ Cần đặt mua hoặc chờ nhập kho
- Xem phần "Xử lý khi thiếu linh kiện" bên dưới

**Nếu ĐỦ linh kiện:**
- ✅ Tiếp tục bước tiếp theo

### Bước 6: Xác nhận lệnh sản xuất

```
1. Click nút "Confirm" ở góc trên
2. Trạng thái chuyển từ "Draft" → "Confirmed"
```

**Sau khi confirm:**
- Hệ thống tự động reserve (giữ) linh kiện
- Tạo work orders (nếu có routing)
- Sẵn sàng để bắt đầu sản xuất

### Bước 7: Bắt đầu sản xuất

```
1. Click nút "Start" (hoặc "Produce")
2. Trạng thái: "In Progress"
```

### Bước 8: Hoàn thành sản xuất

```
1. Click nút "Produce"
2. Xác nhận số lượng thành phẩm
3. Click "Validate"
4. Trạng thái: "Done"
```

**Kết quả:**
- ✅ Linh kiện được trừ khỏi kho
- ✅ Thành phẩm được cộng vào kho
- ✅ Lệnh sản xuất hoàn tất

---

## 🎯 CÁCH 2: TẠO LỆNH SẢN XUẤT TỪ SẢN PHẨM

### Bước 1: Vào danh sách sản phẩm

```
Manufacturing → Products → Products
```

### Bước 2: Chọn sản phẩm cần sản xuất

```
1. Tìm sản phẩm (VD: "Nhà vệ sinh di động")
2. Click vào sản phẩm để mở
```

### Bước 3: Tạo Manufacturing Order

```
1. Click nút "Manufacturing Orders" ở góc trên
2. Hoặc click smart button "Manufacturing Orders" (nếu có)
3. Click "Create"
4. Điền thông tin như Cách 1
```

---

## 🎯 CÁCH 3: TỪ ĐỦN HÀNG (SALES ORDER)

### Khi có đơn hàng từ khách

```
1. Sales → Orders → Quotations
2. Tạo quotation mới cho khách
3. Thêm sản phẩm cần sản xuất
4. Confirm quotation → chuyển thành Sales Order
5. Hệ thống tự động tạo Manufacturing Order (nếu cấu hình)
```

**Hoặc tạo thủ công:**
```
1. Mở Sales Order
2. Tab "Other Info" → Click "Manufacturing Orders"
3. Create MO từ đây
```

---

## ⚠️ XỬ LÝ KHI THIẾU LINH KIỆN

### Trường hợp 1: Thiếu một vài linh kiện

**Option A: Đặt mua linh kiện thiếu**

```
1. Vào: Inventory → Operations → Replenishment
2. Hoặc: Purchase → Orders → Requests for Quotation → Create
3. Chọn vendor (nhà cung cấp)
4. Thêm linh kiện thiếu vào RFQ
5. Confirm → chuyển thành Purchase Order
6. Nhận hàng vào kho
7. Quay lại Manufacturing Order để tiếp tục
```

**Option B: Tạo Purchase Request**

```
1. Smart Procurement → Purchase Requests → Create
2. Thêm linh kiện thiếu
3. Submit request
4. Manager approve
5. Tự động tạo Purchase Order
```

**Option C: Điều chuyển từ kho khác**

```
1. Inventory → Operations → Transfers
2. Tạo Internal Transfer
3. Chuyển linh kiện từ kho A sang kho B
4. Validate transfer
```

### Trường hợp 2: Thiếu nhiều linh kiện

**Hoãn lệnh sản xuất:**

```
1. Manufacturing Order → Edit
2. Thay đổi "Scheduled Date" sang ngày sau
3. Save
4. Đặt mua đủ linh kiện trước
```

### Trường hợp 3: Không thể mua linh kiện ngay

**Giảm số lượng sản xuất:**

```
1. Manufacturing Order → Edit
2. Giảm "Quantity" xuống số có thể sản xuất
3. Số lượng linh kiện tự động tính lại
4. Save và Continue
```

---

## 📊 THEO DÕI TIẾN ĐỘ SẢN XUẤT

### Dashboard Manufacturing

```
Manufacturing → Dashboard
```

**Xem:**
- 📋 Tổng số MO đang chờ
- ⏳ MO đang sản xuất
- ✅ MO hoàn thành hôm nay/tuần/tháng
- ⚠️ MO trễ hạn

### Báo cáo chi tiết

```
Manufacturing → Reporting → Manufacturing Analysis
```

**Lọc theo:**
- Sản phẩm
- Thời gian
- Trạng thái
- Người chịu trách nhiệm

---

## 💡 MẸO VÀ LƯU Ý

### 1. Kiểm tra BOM trước khi tạo MO

```
Manufacturing → Products → Bills of Materials
```

Đảm bảo:
- ✅ BOM đã có đầy đủ linh kiện
- ✅ Số lượng mỗi linh kiện chính xác
- ✅ BOM đang active

### 2. Cấu hình tự động tạo MO từ Sales Order

```
1. Mở sản phẩm
2. Tab "Inventory"
3. Routes: Tích "Manufacture"
4. Chọn BOM tương ứng
5. Save
```

Từ giờ khi có Sales Order → Tự động tạo MO

### 3. Sử dụng Barcode để xuất linh kiện

```
1. Cài app "Barcode"
2. Scan barcode sản phẩm
3. Scan barcode linh kiện
4. Nhanh hơn nhập thủ công
```

### 4. Work Orders và Routing

Nếu sản xuất có nhiều bước:

```
1. Tạo Work Centers (trạm làm việc)
2. Tạo Routing (quy trình sản xuất)
3. Gán Routing cho BOM
4. MO sẽ tự động tạo Work Orders
```

### 5. Quality Control

```
1. Cài app "Quality"
2. Tạo Quality Check Point
3. Gán vào MO
4. Kiểm tra chất lượng trong quá trình sản xuất
```

---

## 🔍 VỊ TRÍ CÁC MENU QUAN TRỌNG

### Tạo Manufacturing Order
```
Manufacturing → Operations → Manufacturing Orders → Create
```

### Xem Bill of Materials
```
Manufacturing → Products → Bills of Materials
```

### Quản lý linh kiện
```
Inventory → Products → Components
```
Hoặc:
```
Smart Inventory → Components
```

### Kiểm tra tồn kho
```
Inventory → Reporting → Stock Report
```

### Đặt mua linh kiện
```
Purchase → Orders → Requests for Quotation → Create
```
Hoặc:
```
Smart Procurement → Purchase Requests → Create
```

### Xuất linh kiện cho sản xuất
```
Smart Inventory → Component Issues → Create
```

### Dashboard tổng quan
```
Manufacturing → Dashboard
```

---

## 📸 SƠ ĐỒ QUY TRÌNH

```
┌─────────────────┐
│  Nhận đơn hàng  │
│  (Sales Order)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Tạo Manufacturing│
│      Order      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     THIẾU      ┌──────────────┐
│ Kiểm tra BOM &  │────────────────▶│ Đặt mua LK   │
│   Tồn kho LK    │                 │(Purchase Req)│
└────────┬────────┘                 └──────┬───────┘
         │ ĐỦ                              │
         │                                 │
         │◀────────────────────────────────┘
         │
         ▼
┌─────────────────┐
│   Confirm MO    │
│  (Reserve LK)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Xuất linh kiện │
│(Component Issue)│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Bắt đầu sản xuất│
│   (Start MO)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Hoàn thành SX  │
│  (Validate MO)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Nhập thành phẩm │
│    vào kho      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Giao hàng cho  │
│   khách hàng    │
└─────────────────┘
```

---

## 📞 HỖ TRỢ

Nếu gặp vấn đề:
1. Check log: Settings → Technical → Logging
2. Enable debug mode: URL + `?debug=1`
3. Xem document: [Odoo Manufacturing Guide](https://www.odoo.com/documentation/17.0/applications/inventory_and_mrp/manufacturing.html)

---

**Cập nhật lần cuối**: 2026-06-06
