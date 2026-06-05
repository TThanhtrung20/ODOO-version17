# Chức năng, luồng sử dụng & module cần bật

Tài liệu đánh giá mức độ sẵn sàng, mô tả chức năng và luồng vận hành cho dự án **Smart ERP** (Odoo 17/18 + addon `smart_*`).

| Tài liệu | Mục đích | Phạm vi |
|----------|----------|---------|
| [HUONG_DAN_SU_DUNG.md](./HUONG_DAN_SU_DUNG.md) | **Thao tác từng tính năng** (25+ mục, gồm §7b Production Pick List) | Người dùng cuối |
| [CHUC_NANG_VA_LUONG.md](./CHUC_NANG_VA_LUONG.md) | Đánh giá, luồng, module cần bật | PM / triển khai |
| [HUONG_DAN_HE_THONG.md](./HUONG_DAN_HE_THONG.md) | Docker, phân quyền, xử lý lỗi, model | Vận hành / IT |
| [inventory.md](./inventory.md) | UC nghiệp vụ (UC-KHO-02, …), vai trò | BA / nghiệp vụ |
| [README.md](./README.md) | Khởi động nhanh, lệnh upgrade | Dev mới |

---

## 1. Đánh giá tổng quan

### 1.1. Kết luận nhanh

| Nhóm | Đánh giá | Ghi chú |
|------|----------|---------|
| **Kho + phiếu nhập tổng hợp** | Ổn, dùng production | Luồng chính đã triển khai đầy đủ; Confirm Receipt validate luôn stock |
| **Mua hàng & đề xuất** | Ổn | Có script kiểm thử tích hợp (`scripts/test_smart_workflow.py`) |
| **Barcode** | Ổn, giới hạn rõ | Chỉ quét `product.product`; linh kiện nhập qua Inbound/Component Receipt |
| **Sản xuất / Bảo trì** | Menu tích hợp | Dùng app Odoo chuẩn (`mrp`, `maintenance`), không custom workflow |
| **Chấm công** | Khá ổn, cần cấu hình | Model riêng `smart.hr.attendance`; chưa có script test tự động |
| **smart_hr** | Không dùng | `installable: False` — dùng HR chuẩn |

**Chưa “ổn hết” theo nghĩa sản phẩm đóng gói:** chấm công chưa có bộ test tự động như mua hàng; MRP/Maintenance phụ thuộc cấu hình Odoo chuẩn; import NVLSX cần `openpyxl` trên container.

### 1.2. Bảng chức năng theo module Smart

| Module | Version | Mức sẵn sàng | Chức năng chính | Hạn chế / rủi ro |
|--------|---------|--------------|-----------------|------------------|
| `smart_inventory` | 9.3.4 | **Cao** | Phiếu nhập tổng hợp, linh kiện, BOM SP, **Production Pick List** (checklist + ghi người lấy từng dòng), dashboard, cảnh báo tồn | Confirm Receipt / Issue không hoàn tác; MO chưa gắn tự động MRP |
| `smart_procurement` | 1.0.1 | **Cao** | Menu PO/RFQ/Vendor, nhóm quyền Smart | Không có logic nghiệp vụ riêng |
| `smart_purchase_request` | 1.2.0 | **Cao** | Đề xuất 3 loại, phê duyệt, tạo PO, thiết bị từ nhập kho, import NVLSX | NVLSX cần `openpyxl`; cấu trúc Excel cố định |
| `smart_manufacturing` | 1.0.0 | **Trung bình** | Gom menu MRP + Maintenance dưới Kho thông minh | Không mở rộng MO/BOM tùy Smart |
| `smart_barcode` | 1.0.1 | **Cao** | Quét mã trên `stock.picking` IN | Không quét linh kiện Smart |
| `smart_attendance` | 2.2.1 | **Khá cao** | Check-in/out (systray), ca làm, lễ, đơn nghỉ/muộn/sớm, báo cáo | Cần gán `hr.employee` ↔ user; kiosk chỉ là mode ghi nhận, không app kiosk riêng |
| `smart_hr` | 2.0.0 | **Không dùng** | Deprecated | Cài `hr` chuẩn |
| `hello_odoo` | 1.0.0 | Tùy chọn | Demo | — |

### 1.3. Kiểm thử tự động hiện có

```bash
# Trong container — luồng đề xuất mua + thiết bị
odoo shell -d odoo_tutorial --no-http < scripts/test_smart_workflow.py
```

Script kiểm tra: module đã cài, đề xuất vật tư → duyệt → PO; đề xuất thiết bị → chặn Purchasing trước Giám đốc → nhập kho → tạo Equipment.

**Chưa có** script tương tự cho: phiếu nhập tổng hợp, barcode, chấm công.

---

## 2. Module Odoo cần bật (Apps)

### 2.1. Bắt buộc theo phạm vi

| Apps (tên hiển thị) | Technical name | Khi nào cần |
|---------------------|----------------|-------------|
| **Inventory** | `stock` | Luôn — nền cho Smart Inventory |
| **Purchase** | `purchase` | Luôn — mua hàng, PO |
| *(tự cài khi cài Purchase)* | `purchase_stock` | Liên kết PO ↔ nhập kho |
| **Employees** | `hr` | Chấm công (`smart_attendance`) |

### 2.2. Theo từng luồng nghiệp vụ

| Luồng | Module Odoo thêm | Addon Smart |
|-------|------------------|-------------|
| Chỉ kho + linh kiện + nhập tổng hợp | `stock`, `purchase`, `purchase_stock` | `smart_inventory` |
| + Menu mua hàng & quyền Smart | (như trên) | + `smart_procurement` |
| + Đề xuất mua / thiết bị / NVLSX | + `maintenance` (thiết bị) | + `smart_purchase_request` |
| + Quét mã phiếu IN | (như trên) | + `smart_barcode` |
| + Menu sản xuất & bảo trì | + `mrp`, `maintenance` | + `smart_manufacturing` |
| + Chấm công | + `hr` (không cần `hr_attendance`) | + `smart_attendance` |

### 2.3. Không bắt buộc / không dùng trong repo

| Module | Ghi chú |
|--------|---------|
| `hr_attendance` (Odoo) | **Không cài** — Smart Attendance thay thế bằng `smart.hr.attendance` |
| `approvals` | `inventory.md` có nhắc UC phê duyệt — **thực tế** dùng workflow trong `smart.purchase.request` |
| `barcodes` (Enterprise) | Không cần — dùng `smart_barcode` |
| `smart_hr` | **Không cài** — deprecated |

### 2.4. Thứ tự cài addon Smart (khuyến nghị)

Odoo tự xử lý `depends` trong `__manifest__.py`. Thứ tự logic:

```
1. smart_inventory          (stock, purchase_stock)
2. smart_procurement        (purchase, smart_inventory)
3. smart_purchase_request   (+ maintenance, smart_procurement)
4. smart_barcode            (smart_inventory)
5. smart_manufacturing      (+ mrp, smart_purchase_request)
6. smart_attendance         (hr, mail)   — độc lập với kho
```

**Gói đầy đủ (khuyến nghị demo/sản xuất nhỏ):**

`stock`, `purchase`, `purchase_stock`, `maintenance`, `mrp`, `hr`  
→ cài tất cả `smart_*` trừ `smart_hr` và `hello_odoo`.

### 2.5. Checklist sau khi cài Apps

1. Database: **`odoo_tutorial`** (không dùng DB `odoo` mặc định Postgres).
2. **Settings → Users:** gán nhóm Smart Procurement + Stock User / Officer.
3. **Settings → Users:** mỗi NV chấm công có **Related User** trên `hr.employee`.
4. **Smart Attendance → Configuration:** tạo **Work rules & schedule**, **Public holidays** (nếu dùng chặn lễ/ngày nghỉ).
5. **Settings → Languages:** `vi_VN` + upgrade module để nạp `.po`.
6. `docker exec odoo odoo -u smart_inventory,... -d odoo_tutorial -c /etc/odoo/odoo.conf --stop-after-init`

---

## 3. Phụ thuộc addon (sơ đồ)

```mermaid
flowchart TB
    subgraph odoo_std [Odoo chuẩn]
        stock[stock]
        purchase[purchase]
        ps[purchase_stock]
        mrp[mrp]
        maint[maintenance]
        hr[hr]
    end

    SI[smart_inventory]
    SP[smart_procurement]
    SPR[smart_purchase_request]
    SB[smart_barcode]
    SM[smart_manufacturing]
    SA[smart_attendance]

    stock --> SI
    ps --> SI
    purchase --> SP
    SI --> SP
    SP --> SPR
    maint --> SPR
    SI --> SPR
    SI --> SB
    stock --> SB
    SPR --> SM
    mrp --> SM
    maint --> SM
    SI --> SM
    hr --> SA
```

---

## 4. Chức năng & luồng theo domain

### 4.1. Kho thông minh (`smart_inventory`)

**Chức năng**

| Chức năng | Model / màn hình | Trạng thái |
|-----------|------------------|------------|
| Dashboard KPI | Client action Overview | Ổn |
| Phiếu nhập tổng hợp (SP + linh kiện) | `smart.inbound.receipt` | Ổn — luồng khuyến nghị |
| Nhập linh kiện lẻ | `smart.component.receipt` | Ổn |
| Xuất / lắp linh kiện | `smart.component.issue` | Ổn |
| Lấy vật tư sản xuất (UC-KHO-02) | **Production Pick List** → tick Checked → Confirm | Ổn — ghi từng dòng: vật tư, SL, **Picked By**, **Picked At**; Usage + trừ tồn khi Confirm |
| Master linh kiện + serial | `smart.component`, `smart.component.unit` | Ổn |
| BOM linh kiện trên sản phẩm | `smart.product.component.line` | Ổn |
| Cảnh báo tồn (Min Qty / Critical) | Trường trên `product` | Ổn |
| PO có cột Component | `purchase.order.line` | Ổn — nhận qua Inbound tab Components |

**Luồng nhập kho khuyến nghị (UC-KHO tổng hợp)**

```mermaid
flowchart LR
    A[Tạo Inbound Receipt] --> B[Tab Products]
    A --> C[Tab Components]
    B --> D[Confirm Receipt]
    C --> D
    D --> E[stock.picking done]
    D --> F[component.receipt done]
    E --> G[Tồn SP tăng]
    F --> H[Tồn linh kiện tăng]
```

**Bước sử dụng**

1. **Kho thông minh → Operations → Transfers → Inbound Receipts → New**
2. Chọn kho, loại thao tác IN, (tuỳ chọn) **Đơn mua** → load dòng sản phẩm / linh kiện từ PO
3. Tab **Products** / **Components** — kiểm tra số lượng, serial nếu có
4. **Confirm Receipt** — hệ thống validate phiếu stock và xác nhận nhập linh kiện
5. In PDF qua nút **Print** nếu cần

**Lưu ý:** Sau Confirm **không** reset draft; kiểm tra kỹ trước khi xác nhận.

**Luồng phụ — chỉ linh kiện**

```
Component Receipts (hoặc chỉ tab Components trên Inbound) → Confirm
```

**Luồng phụ — chỉ sản phẩm từ PO Odoo**

```
PO Confirm → Stock Receipts Odoo → Validate (hoặc quét barcode trên IN)
```

**Luồng xuất vật tư sản xuất (UC-KHO-02)**

```mermaid
flowchart LR
    MO[Mã MO / lịch SX] --> P[Production Pick List draft]
    P --> C[Tick Checked từng vật tư]
    C --> F[Confirm Issue]
    F --> S[Tồn linh kiện giảm]
    F --> U[Component Usage: ai lấy, lúc nào, SL]
```

Hướng dẫn từng bước: [HUONG_DAN_SU_DUNG.md §7b](./HUONG_DAN_SU_DUNG.md#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02).

---

### 4.2. Mua hàng & đề xuất (`smart_procurement` + `smart_purchase_request`)

**Chức năng**

| Chức năng | Trạng thái |
|-----------|------------|
| Menu RFQ / PO / Vendor / Import NVLSX | Ổn |
| Nhóm quyền Requester → Dept → Director → Purchasing → Warehouse | Ổn |
| Đề xuất Materials / Equipment / Service | Ổn |
| Workflow phê duyệt | Ổn — Equipment bắt buộc Giám đốc |
| Tạo PO từ đề xuất | Ổn |
| Tự tạo Maintenance Equipment sau nhập thiết bị | Ổn (đã test script) |
| Import NVLSX Excel | Ổn nếu có `openpyxl` |

**Luồng đề xuất vật tư**

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> submitted: Submit
    submitted --> dept_approved: Dept Approve
    dept_approved --> approved: Purchasing Approve
    approved --> po_created: Create PO
    po_created --> done: Nhập kho xong
    submitted --> rejected: Reject
    dept_approved --> rejected: Reject
```

**Luồng đề xuất thiết bị** (thêm bước Giám đốc)

```
Draft → Submitted → Dept Approved → Director Approved → Approved → PO Created
→ Confirm PO → Nhập kho (IN) → Validate → Tự tạo Equipment → Done
```

**Bước sử dụng (vật tư)**

1. **Procurement → Purchase Requests → New** — loại Materials, thêm dòng SP
2. **Submit** → Trưởng BP **Dept. Approve** → Purchasing **Approve**
3. **Create Purchase Order** → xử lý PO trên Odoo
4. Nhận hàng: **Inbound Receipts** (SP + linh kiện) **hoặc** Stock Receipts (chỉ SP)

**Bước sử dụng (thiết bị)**

1. Loại **Equipment** — sau Dept phải **Director Approve** rồi mới **Approve** (Purchasing)
2. Tạo PO, nhận kho, validate IN → mở stat **Equipment**

---

### 4.3. Barcode (`smart_barcode`)

**Chức năng:** Wizard quét mã trên phiếu `stock.picking` đang mở (incoming).

**Luồng**

```
Mở phiếu IN (draft/assigned) → Scan Barcode → nhập mã SP → Add → Validate picking
```

| Đối tượng quét | Kết quả |
|----------------|---------|
| `product.product` (barcode / default_code) | Thêm/cập nhật dòng move |
| Linh kiện Smart | Thông báo lỗi — dùng Inbound/Component Receipt |

**Đánh giá:** Ổn cho SP; không thay thế nhập linh kiện.

---

### 4.4. Sản xuất & bảo trì (`smart_manufacturing`)

**Chức năng thực tế:** Chỉ **gom menu** tới app Odoo:

- Manufacturing Orders, BOM, Work Orders
- Maintenance requests, Equipment

**Luồng:** Dùng như Odoo chuẩn; liên kết nghiệp vụ thiết bị qua đề xuất Equipment (mục 4.2).

**Đánh giá:** Ổn nếu đã cài `mrp` + `maintenance` và train user theo Odoo; không có automation Smart riêng cho MO.

---

### 4.5. Chấm công (`smart_attendance`)

**Chức năng**

| Chức năng | Trạng thái |
|-----------|------------|
| Check-in / Check-out | Ổn — systray, form NV, manual |
| Ghi GPS / IP / trình duyệt | Ổn (systray gửi tọa độ nếu có) |
| Ca làm theo tuần + ngày lễ | Ổn — `smart.attendance.config` |
| Muộn / về sớm (tolerance, strict/warn) | Ổn |
| Đơn: nghỉ có lương, không lương, phép tháng, muộn, về sớm | Ổn |
| Hạn mức phép tháng | Ổn — kiểm tra khi Submit/Approve |
| Báo cáo / Overview officer | Ổn |
| Tích hợp `hr.employee` chuẩn | Ổn — **không** dùng `hr.attendance` Odoo |

**Luồng chấm công hàng ngày**

```mermaid
flowchart TD
    U[User đăng nhập] --> E{hr.employee\nlinked user?}
    E -->|Không| W[Cảnh báo thiếu employee]
    E -->|Có| S[Systray Check In/Out]
    S --> R[smart.hr.attendance]
    R --> C{Config:\nschedule / holiday}
    C -->|strict| B[Chặn ngoài giờ]
    C -->|warn| OK[Ghi nhận + cảnh báo]
    C -->|none| OK
```

**Luồng đơn nghỉ / muộn / về sớm**

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> submitted: Submit
    submitted --> approved: Officer Approve
    submitted --> refused: Refuse
    approved --> [*]
    refused --> [*]
```

**Bước triển khai chấm công**

1. Cài **Employees** (`hr`) + **Smart Attendance**
2. **Employees →** mỗi NV: tab **HR Settings** — **Related User**
3. **Settings → Smart Attendance** (hoặc app **Configuration**): bật systray, cấu hình giờ chuẩn / enforcement
4. **Work rules & schedule** — thiết lập ca; **Public holidays** nếu chặn ngày lễ
5. Gán user: **Officer** (quản lý ca nhân viên được gán Attendance Manager) hoặc **Administrator**
6. NV: check-in từ icon đồng hồ góc phải; HR: **Smart Attendance → Leave requests** duyệt đơn

**Hạn chế cần biết**

- Chưa có kiosk UI riêng (mode `kiosk` chỉ lưu nguồn thao tác).
- Phê duyệt đơn một cấp (Officer), không workflow nhiều cấp như đề xuất mua.
- Cần cấu hình quota **monthly paid leave** trên config công ty.

---

## 5. Luồng nghiệp vụ tổng hợp (end-to-end)

### 5.1. Từ đề xuất đến tồn kho (đầy đủ)

```mermaid
flowchart TB
    PR[Đề xuất mua\nsmart.purchase.request]
    PR -->|Duyệt| AP[Approved]
    AP --> PO[Purchase Order]
    PO -->|Confirm| IN{Nhập kho}
    IN -->|Inbound Receipt| T1[Tồn SP + linh kiện]
    IN -->|Stock Receipt only| T2[Tồn SP]
    PO -->|Dòng Component| IN
```

### 5.2. Linh kiện gắn sản phẩm & lấy vật tư SX

```
Tạo Component → (tuỳ chọn) Track by Unit → Nhập tồn
→ Cấu hình BOM trên Product
→ Production Pick List (lịch + MO) → NV tick checklist → Confirm Issue
→ Component Usage (vật tư, SL, Picked By, thời gian) → Tồn giảm
```

### 5.3. Cảnh báo & bổ sung

```
Đặt Min Qty / Critical trên sản phẩm → Overview / Stock Alerts → Replenishment hoặc đề xuất mua
```

---

## 6. Phân quyền tóm tắt

### 6.1. Kho & mua hàng (Smart Procurement)

| Nhóm | Vai trò |
|------|---------|
| Requester | Tạo đề xuất |
| Department Manager | Duyệt bộ phận |
| Board / Director | Duyệt thiết bị |
| Purchasing | Duyệt cuối, PO, import NVLSX |
| Warehouse Operator | Thủ kho (kế thừa Stock User) |

### 6.2. Chấm công

| Nhóm | Vai trò |
|------|---------|
| Internal User | Đọc công của mình; check-in systray |
| Officer | Quản lý NV có Attendance Manager = user này |
| Administrator | Toàn quyền + cấu hình |

Chi tiết gán quyền: [HUONG_DAN_HE_THONG.md §4.2, §smart_attendance](./HUONG_DAN_HE_THONG.md).

---

## 7. Việc nên làm tiếp (khuyến nghị)

| Ưu tiên | Hạng mục |
|---------|----------|
| Cao | Chạy `test_smart_workflow.py` sau mỗi thay đổi purchase/inventory |
| Cao | Bổ sung test shell cho Inbound Receipt (SP + component) |
| Trung bình | Test tự động check-in + duyệt đơn nghỉ |
| Trung bình | Cập nhật `inventory.md` — bỏ phụ thuộc Approvals app, thêm UC chấm công |
| Thấp | Gắn tự động `mrp.production` vào Production Pick List |
| Thấp | Xuất từng phần — nhiều NV trên cùng phiếu |

---

## 8. Lệnh upgrade tham chiếu

```bash
docker exec odoo odoo \
  -u smart_inventory,smart_procurement,smart_purchase_request,smart_manufacturing,smart_barcode,smart_attendance \
  -d odoo_tutorial -c /etc/odoo/odoo.conf --stop-after-init
docker restart odoo
```

---

*Tác giả addon: LongDevLor · Giấy phép: LGPL-3 · Cập nhật theo manifest tại thời điểm biên soạn.*
