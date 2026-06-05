# Hướng dẫn hệ thống Smart ERP (Odoo 17 / 18)

Tài liệu mô tả các chức năng đã triển khai, cách sử dụng và cấu hình cho dự án **odoo-manager**.

> **Hướng dẫn sử dụng từng tính năng (các bước):** [HUONG_DAN_SU_DUNG.md](./HUONG_DAN_SU_DUNG.md)  
> **Đánh giá sẵn sàng, luồng tổng hợp, module Apps cần bật:** [CHUC_NANG_VA_LUONG.md](./CHUC_NANG_VA_LUONG.md)  
> **Tài liệu nghiệp vụ chi tiết (use case, vai trò):** [inventory.md](./inventory.md)

---

## 1. Tổng quan

| Hạng mục | Mô tả |
|----------|--------|
| **Nền tảng** | Odoo 17 hoặc 18 Community |
| **Triển khai** | Docker Compose (`postgres` + `odoo`) |
| **URL mặc định** | http://localhost:8069 |
| **Database bắt buộc** | **`odoo_tutorial`** (đã cấu hình trong `config/odoo.conf`) |
| **Addon tùy chỉnh** | `addons/smart_*` |

### 1.1. Các module addon

| Module | Tên hiển thị | Vai trò |
|--------|--------------|---------|
| `smart_inventory` | **Kho thông minh** | Kho, linh kiện, **phiếu nhập tổng hợp**, dashboard, i18n `vi_VN` |
| `smart_procurement` | Smart Procurement | Menu mua hàng + nhóm quyền phê duyệt |
| `smart_purchase_request` | Smart Purchase Request | Đề xuất mua / thiết bị + workflow |
| `smart_manufacturing` | Smart Manufacturing & Maintenance | Sản xuất + bảo trì (menu tích hợp) |
| `smart_barcode` | Smart Barcode | Quét mã vạch phiếu nhập (Community, miễn phí) |
| `smart_attendance` | Smart Attendance | Chấm công trên `hr.employee`, đơn nghỉ, ca làm (không dùng `hr_attendance`) |
| `smart_hr` | Smart HR | **Deprecated** — không cài; dùng `hr` chuẩn |
| `hello_odoo` | Hello Odoo | Module demo (tùy chọn) |

### 1.2. Module Odoo chuẩn cần cài

Bảng đầy đủ theo luồng: [CHUC_NANG_VA_LUONG.md §2](./CHUC_NANG_VA_LUONG.md).

- **Inventory** (`stock`)
- **Purchase** (`purchase`, `purchase_stock`)
- **Employees** (`hr`) — bắt buộc cho Smart Attendance
- **Manufacturing** (`mrp`) — nếu dùng sản xuất
- **Maintenance** (`maintenance`) — nếu dùng thiết bị / bảo trì

---

## 2. Cài đặt và vận hành

### 2.1. Khởi động

```bash
cd /path/to/odoo-tutorial
docker compose up -d
docker restart odoo   # sau khi đổi config/odoo.conf
```

- Odoo: cổng **8069**
- PostgreSQL: cổng **17083** (host) → 5432 (container)

> **Quan trọng — database:** Addon Smart chỉ được cài trên **`odoo_tutorial`**. Database tên `odoo` (mặc định Postgres) **không** có `smart_inventory` → menu **Phiếu nhập tổng hợp** sẽ không xuất hiện. File `config/odoo.conf` đã đặt `db_name = odoo_tutorial` để tránh nhầm.

**Kiểm tra module đã cập nhật (trong container):**

```bash
docker exec odoo-postgres psql -U odoo -d odoo_tutorial -tAc \
  "SELECT name, state, latest_version FROM ir_module_module WHERE name='smart_inventory';"
```

Kết quả mong đợi: `smart_inventory|installed|18.0.9.3.4` (manifest `9.3.4`)

### 2.2. Cập nhật module sau khi sửa code

```bash
docker exec odoo odoo -u smart_inventory,smart_procurement,smart_purchase_request,smart_manufacturing,smart_barcode,smart_attendance -d odoo_tutorial -c /etc/odoo/odoo.conf --stop-after-init
docker restart odoo
```

Chỉ một module:

```bash
docker exec odoo odoo -u smart_inventory -d odoo_tutorial --stop-after-init
docker restart odoo
```

### 2.3. Trình duyệt

- Sau khi nâng cấp module hoặc đổi JS/CSS: **Ctrl+Shift+R** (hard refresh).
- Overview: http://localhost:8069/odoo/smart-inventory

### 2.4. Cấu hình

| File | Nội dung |
|------|----------|
| `docker-compose.yml` | Container, volume `./addons` → `/mnt/extra-addons` |
| `config/odoo.conf` | DB, `addons_path` |

### 2.5. Ngôn ngữ tiếng Việt

1. **Settings → Languages** → cài / kích hoạt **Vietnamese**
2. User: **Preferences → Language** → **Tiếng Việt**
3. Upgrade module để nạp file `i18n/vi_VN.po`:

```bash
docker exec odoo odoo -u smart_inventory,smart_barcode,smart_purchase_request,smart_procurement,smart_manufacturing,smart_hr,smart_attendance -d odoo_tutorial --stop-after-init
docker restart odoo
```

4. **Ctrl+Shift+R** trên trình duyệt

| Module | File dịch |
|--------|-----------|
| smart_inventory | `addons/smart_inventory/i18n/vi_VN.po` |
| smart_barcode | `addons/smart_barcode/i18n/vi_VN.po` |
| smart_purchase_request | `addons/smart_purchase_request/i18n/vi_VN.po` |
| smart_procurement | `addons/smart_procurement/i18n/vi_VN.po` |
| smart_manufacturing | `addons/smart_manufacturing/i18n/vi_VN.po` |
| smart_hr | `addons/smart_hr/i18n/vi_VN.po` |
| smart_attendance | `addons/smart_attendance/i18n/vi_VN.po` |

Dashboard Overview dùng chuỗi tiếng Anh trong code + `_t()` trên JS; sau upgrade và chọn `vi_VN` sẽ hiển thị tiếng Việt thống nhất.

---

## 3. Ứng dụng Kho thông minh (Smart Inventory)

Hướng dẫn thao tác từng tính năng (bước 1-2-3): [HUONG_DAN_SU_DUNG.md — Phần A](./HUONG_DAN_SU_DUNG.md#phần-a--kho-thông-minh).

**Menu gốc:** Kho thông minh (Smart Inventory)

### 3.1. Overview — Tổng quan kho

Dashboard tùy chỉnh (client action), gồm:

| Thành phần | Chức năng |
|------------|-----------|
| **KPI** | Cần nhận, Cần giao, Đang chờ, Trễ hạn, Cảnh báo tồn — bấm để mở danh sách tương ứng |
| **Truy cập nhanh** | Sản phẩm, Linh kiện, Bổ sung tồn, Kiểm kê |
| **Hoạt động theo kho** | Thẻ từng loại thao tác (nhập / giao / nội bộ) + nút **Mở** |

**Lưu ý KPI Cảnh báo tồn:** chỉ đếm sản phẩm **đã cấu hình** `Min Qty > 0` hoặc **Critical Item**, và đang ở trạng thái Low / Out / Over. Sản phẩm chưa đặt ngưỡng không tính là cảnh báo.

### 3.2. Operations — Vận hành kho

#### Chuyển kho (Transfers)

| Menu | Mô tả |
|------|--------|
| **Inbound Receipts** | **Phiếu nhập tổng hợp** (sản phẩm + linh kiện, một lần xác nhận) |
| **Production Pick List** | **Phiếu lấy vật tư sản xuất** — lịch/MO, checklist tick từng dòng, Confirm trừ tồn (UC-KHO-02) |
| **Stock Receipts (Odoo)** | Phiếu nhập stock chuẩn (từ PO / thủ công, chỉ sản phẩm) |
| **Deliveries** | Lệnh giao hàng |
| **Internal** | Chuyển kho nội bộ |
| **Component Receipts** | Nhập linh kiện lẻ (khi không dùng phiếu tổng hợp) |

#### Phiếu nhập tổng hợp (`smart.inbound.receipt`) — **khuyến nghị**

1. **Operations → Transfers → Inbound Receipts** → **New**
2. Điền như phiếu Receipts: **Nhập từ**, **Tham chiếu NCC**, **Chứng từ gốc**, **Đơn mua** (chọn PO → tự load dòng sản phẩm), **Loại thao tác**, **Kho**, **Vị trí**, ngày, người phụ trách
3. Tab **Products**: thêm sản phẩm Odoo (BOM-xxx, hàng lưu kho) + số lượng
4. Tab **Components**: thêm linh kiện Smart:
   - **Tồn theo số lượng** (vd. Bát Z NLMT): cột **Qty (bulk)** — nhập `1`, `10`, …
   - **Theo mã seri** (vd. Water Sensor): cột **Mã seri** — mỗi dòng một mã (`SN-001`, …); **Qty** tự đếm, không gõ tay. Tắt theo mã seri: form linh kiện → bỏ tick **Theo dõi theo mã đơn vị**
5. **Confirm Receipt** → hệ thống tự:
   - Tạo & validate phiếu `stock.picking` (nếu có dòng sản phẩm)
   - Tạo & xác nhận phiếu nhập linh kiện (nếu có dòng linh kiện)
6. Mở stat button **Stock Receipt** / **Components** để xem chứng từ con
7. **In** — nút **Print** trên form (hoặc menu **In** / **Print** trên action) → PDF phiếu nhập tổng hợp (sản phẩm + linh kiện + chữ ký)

| Loại dòng | Sau Confirm Receipt |
|-----------|---------------------|
| Sản phẩm | Tồn `stock` tăng (phiếu IN liên kết) |
| Linh kiện | Tồn `smart.component` tăng (phiếu CPR liên kết) |

Màn hình **Stock Receipts (Odoo)** vẫn dùng khi chỉ nhập từ PO thuần Odoo hoặc quét mã trên phiếu IN có sẵn.

**Phân biệt nhanh:**

| Câu hỏi | Trả lời |
|---------|---------|
| Nhập thép `BOM-xxx` + linh kiện Smart một lần? | **Inbound Receipts** → tab Products + Components → Confirm |
| Chỉ nhập từ PO Odoo / quét mã? | **Stock Receipts (Odoo)** |
| Chỉ nhập linh kiện, không có sản phẩm? | **Component Receipts** hoặc tab Components trên phiếu tổng hợp |
| Linh kiện có trong dropdown Sản phẩm trên phiếu IN? | **Không** — linh kiện không phải `product.product` |

**Model & chứng từ sinh ra:**

| Model | Mã / vai trò |
|-------|----------------|
| `smart.inbound.receipt` | Phiếu tổng hợp `INB/YYYY/xxxxx` |
| `stock.picking` | Phiếu IN Odoo (tự sinh khi có dòng sản phẩm) |
| `smart.component.receipt` | Phiếu nhập linh kiện `CPR/…` (tự sinh khi có dòng linh kiện) |

**Lưu ý:** **Confirm Receipt** trên phiếu tổng hợp sẽ **validate luôn** phiếu stock (không để nháp). Cần kiểm tra số lượng trước khi xác nhận.

#### Production Pick List — lấy vật tư sản xuất (UC-KHO-02)

Hướng dẫn đầy đủ: [HUONG_DAN_SU_DUNG.md §7b](./HUONG_DAN_SU_DUNG.md#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02).

| Bước | Ai | Thao tác |
|------|-----|----------|
| 1 | Quản đốc | **Production Pick List → New** — **Scheduled Date**, **Production Order**, tab **Components** |
| 2 | NV lấy hàng | Đăng nhập user mình → tick **Checked** từng dòng (ghi **Picked By** + **Picked At**) |
| 3 | NV lấy hàng | **Confirm Issue** — bắt buộc tick hết (Checklist đủ); **Confirmed By** = user Confirm |
| 4 | Kế toán / kho | **Component Usage** / tab **Pick History** — đối soát vật tư, SL, người lấy, thời gian, MO |

| Trường / chứng từ | Vai trò |
|-------------------|---------|
| `smart.component.issue` (type Production) | Phiếu lấy vật tư + checklist |
| `smart.component.issue.line.is_checked` | Tick đã kiểm từng dòng |
| `smart.component.issue.line.picked_by_id` / `picked_at` | Người lấy + thời điểm tick checklist từng dòng |
| `smart.component.issue.checklist_progress` | Tiến độ checklist (vd. `3/5`) |
| `smart.component.usage` | Lịch sử: component, quantity, **user_id** (Picked By), date, production_reference |

#### Điều chỉnh (Adjustments)

- **Physical Inventory** — Kiểm kê
- **Scrap** — Hủy / thanh lý

#### Mua hàng (Procurement)

Xem mục [4. Smart Procurement](#4-smart-procurement--đề-xuất-mua-hàng).

#### Linh kiện (Components)

| Menu | Mô tả |
|------|--------|
| **Component Categories** | Danh mục linh kiện (cây phân cấp) |
| **Production Pick List** | Phiếu lấy vật tư SX (checklist + Confirm) |
| **Component Issues** | Phiếu xuất linh kiện (Assembly / Production / Internal / Scrap) |
| **Component Usage** | Lịch sử xuất: vật tư, SL, **Picked By**, thời gian, mã MO |
| **Component Stock** | Tồn linh kiện: Chi phí ĐV, Tổng GT, Hiện có, Có thể SD, Nhập, Xuất (như sản phẩm) |
| **Component Units** | Mã đơn vị từng chi tiết (serial/unit code) |

**Mô hình dữ liệu:**

| Model | Vai trò |
|-------|---------|
| `smart.inbound.receipt` | Phiếu nhập tổng hợp (SP + linh kiện) |
| `smart.inbound.receipt.line` | Dòng sản phẩm trên phiếu tổng hợp |
| `smart.inbound.receipt.component.line` | Dòng linh kiện trên phiếu tổng hợp |
| `smart.component` | Master linh kiện (tên, mã, danh mục, kho, tồn) |
| `smart.component.unit` | Mã đơn vị / serial từng chi tiết |
| `smart.component.receipt` | Nhập tồn linh kiện (đơn lẻ hoặc sinh từ phiếu tổng hợp) |
| `smart.component.issue` | Phiếu xuất / lấy vật tư (Production Pick List) |
| `smart.component.usage` | Tiêu hao / lắp linh kiện — ghi người lấy, thời gian, MO |
| `smart.product.component.line` | BOM linh kiện trên sản phẩm |

#### Sản xuất & Bảo trì

Xem mục [5. Smart Manufacturing](#5-smart-manufacturing--maintenance).

#### Barcode Scan

Xem mục [6. Smart Barcode](#6-smart-barcode).

### 3.3. Products — Sản phẩm

| Menu | Mô tả |
|------|--------|
| **Products** | Sản phẩm (template) |
| **Product Variants** | Biến thể |
| **Lots/Serial Numbers** | Lô / serial |
| **Component Categories** | Danh mục linh kiện |
| **Components** | Danh sách master linh kiện |
| **Product Stock** | Tồn theo sản phẩm |
| **Stock Alerts** | Sản phẩm cảnh báo tồn |

**Trường mở rộng trên sản phẩm:**

| Trường | Ý nghĩa |
|--------|---------|
| `smart_min_qty` | Tồn tối thiểu |
| `smart_max_qty` | Tồn tối đa |
| `smart_is_critical` | Hàng quan trọng |
| `smart_warehouse_id` | Kho tính tồn |
| `smart_stock_status` | OK / Low / Out / Over (tự tính) |
| `smart_component_line_ids` | Linh kiện gắn sản phẩm |

**Cấu hình cảnh báo:** vào form sản phẩm → đặt **Min Qty** hoặc tick **Critical** → lưu. Khi tồn tại kho mặc định vượt ngưỡng, sản phẩm xuất hiện trong **Stock Alerts**.

### 3.4. Reporting — Báo cáo

- **Moves Analysis** — Phân tích stock move
- **Purchase Analysis** — (từ `smart_procurement`) Phân tích mua hàng

### 3.5. Configuration — Cấu hình

- Kho, vị trí, routes, loại thao tác, quy tắt putaway, danh mục sản phẩm, reordering rules, đơn vị tính, v.v. (tương đương Inventory chuẩn Odoo, gom trong menu Smart Inventory).

### 3.6. Kho mặc định theo người dùng

**Settings → Users → [User] → tab Preferences (hoặc form user):**

- **Default Warehouse (Smart Inventory)** — Kho dùng cho tồn linh kiện và cảnh báo.

Khi tạo sản phẩm / linh kiện, hệ thống gán kho mặc định theo user hoặc kho đầu tiên của công ty.

---

## 4. Smart Procurement — Đề xuất & mua hàng

Hướng dẫn từng tính năng: [HUONG_DAN_SU_DUNG.md — Phần B](./HUONG_DAN_SU_DUNG.md#phần-b--mua-hàng).

Module **không** tạo app riêng; bổ sung menu dưới **Operations → Procurement** và nhóm quyền.

### 4.1. Menu

| Menu | Mô tả |
|------|--------|
| **Purchase Requests** | Đề xuất mua / thiết bị |
| **Requests for Quotation** | Yêu cầu báo giá |
| **Purchase Orders** | Đơn mua hàng |
| **Vendors** | Nhà cung cấp |
| **Import NVLSX** | Import Excel NVLSX (wizard) |

### 4.1.1. Đơn mua linh kiện (Purchase Orders)

Trên form **Purchase Orders** (`/odoo/purchase-orders/new`), tab dòng đơn có cột **Component** (Linh kiện):

1. Chọn **Component** (ví dụ Water Sensor) — hệ thống tự gắn **sản phẩm mua hàng** phụ (không tăng tồn `stock`).
2. Điền số lượng, đơn giá → **Confirm** PO như bình thường.
3. **Nhận linh kiện:** không dùng phiếu IN Odoo cho dòng linh kiện. Tạo **Inbound Receipts** → chọn **Đơn mua** → tab **Components** tự load từ PO → **Confirm Receipt** (tăng tồn `smart.component`).

| Loại dòng PO | Sau Confirm PO | Nhập tồn |
|--------------|----------------|----------|
| Sản phẩm (không có Component) | Phiếu IN Odoo | Stock Receipts hoặc Inbound tab Products |
| Có cột **Component** | Không sinh stock move | Inbound Receipts tab **Components** |

Lần đầu: trên form linh kiện có thể bấm **Link PO Product** nếu chưa có sản phẩm mua hàng liên kết.

### 4.2. Nhóm quyền (Settings → Users → Groups)

| Nhóm | Quyền chính |
|------|-------------|
| **Requester** | Tạo / gửi đề xuất |
| **Department Manager** | Duyệt cấp bộ phận |
| **Board / Director** | Duyệt đề xuất **thiết bị** |
| **Purchasing** | Duyệt cuối, tạo PO, import NVLSX |
| **Warehouse Operator** | Thủ kho (kế thừa Stock User) |

Mọi **Internal User** mặc định có quyền **Requester**.

---

## 5. Smart Purchase Request — Đề xuất mua hàng

### 5.1. Loại đề xuất

| Loại | Mô tả |
|------|--------|
| **Materials / Spare Parts** | Vật tư, linh kiện |
| **Equipment / Asset** | Thiết bị — cần duyệt Giám đốc |
| **Service** | Dịch vụ |

### 5.2. Trạng thái & workflow

```
Draft → Submitted → Dept. Approved → [Director Approved]* → Approved → PO Created → Done
                              ↘ Rejected / Cancelled

* Director Approved: chỉ với loại Equipment
```

| Nút / Hành động | Ai thực hiện | Điều kiện |
|-----------------|--------------|-----------|
| **Submit** | Người tạo | Có ít nhất 1 dòng |
| **Dept. Approve** | Trưởng bộ phận | Submitted |
| **Director Approve** | Giám đốc | Equipment + Dept. Approved |
| **Approve** | Mua hàng | Dept. Approved (hoặc Director Approved nếu equipment) |
| **Reject** | Người duyệt | Không ở trạng thái Done/PO |
| **Create PO** | Mua hàng | Approved |
| **View PO / Receipt** | Liên quan | Sau khi có PO / nhập kho |

### 5.3. Tạo đề xuất mới

1. **Kho thông minh → Operations → Procurement → Purchase Requests**
2. **New**
3. Điền: loại, kho đích, nhà cung cấp gợi ý, ngày cần, lý do
4. Tab **Lines:** sản phẩm, số lượng, đơn giá dự kiến
5. **Submit**

### 5.4. Tạo đơn mua từ đề xuất

1. Mở đề xuất trạng thái **Approved**
2. **Create Purchase Order**
3. Hệ thống tạo `purchase.order` và chuyển trạng thái **PO Created**
4. Nhận hàng — **một trong hai cách:**
   - **A)** PO tạo phiếu IN Odoo → **Stock Receipts (Odoo)** → Validate (chỉ sản phẩm trên PO)
   - **B)** **Inbound Receipts** → chọn PO: tab Products (sản phẩm) + tab Components (dòng PO có cột Component) → **Confirm Receipt**

### 5.5. Đề xuất thiết bị

- Sau khi nhập kho hoàn tất, hệ thống có thể **tạo bản ghi Maintenance Equipment** từ dòng phiếu nhập.
- Xem qua nút **Equipment** trên form đề xuất.

### 5.6. Import NVLSX (Excel)

**Menu:** Procurement → **Import NVLSX**

1. Đặt file Excel trên server (mặc định wizard: đường dẫn `/tmp/nvlsx.xlsx`)
2. Chọn **Skip existing** nếu không import trùng
3. **Import**

**Yêu cầu server:** thư viện Python `openpyxl` trong container Odoo.

```bash
docker exec -u root odoo pip3 install openpyxl
```

File mẫu / cấu trúc sheet: module đọc sheet dạng `NVLSX THÁNG…` và journal `THÁNG … NVLSX` (xem code `smart_purchase_request/models/nvlsx_import.py`).

---

## 6. Smart Manufacturing & Maintenance

Menu gom dưới **Operations** của Kho thông minh.

### 6.1. Manufacturing

- Lệnh sản xuất (MO)
- Work Orders
- Bills of Materials
- Unbuild Orders

### 6.2. Maintenance

- Dashboard bảo trì
- Yêu cầu bảo trì / Lịch
- Thiết bị / Danh mục thiết bị

### 6.3. Báo cáo

- Work Orders Analysis
- Maintenance Analysis

**Quyền:** nhóm `mrp` / `maintenance` chuẩn Odoo.

---

## 7. Smart Barcode

Quét mã vạch **miễn phí** trên Community (không cần app Barcode trả phí).

### 7.1. Cách dùng

1. **Operations → Barcode Scan** — danh sách phiếu nhập đang mở  
   **hoặc** mở phiếu IN sinh từ **Inbound Receipts** (stat **Stock Receipt**)
2. Trên form phiếu IN: **Scan Barcode** (Quét mã vạch)
3. Quét / gõ mã sản phẩm → **Add**
4. **Validate** phiếu IN (nếu tạo thủ công từ Stock Receipts)

> Phiếu **Inbound Receipts** khi **Confirm Receipt** đã validate IN tự động — không cần quét thêm trừ khi bổ sung dòng sau đó trên IN.

### 7.2. Lưu ý

- Quét được **sản phẩm Odoo** (`barcode` / `default_code` trên `product.product`).
- **Linh kiện** (`smart.component.unit`): quét trả thông báo — tồn linh kiện quản lý riêng; nhập qua **Inbound Receipts** (tab Components) hoặc **Component Receipts**.
- Không cần app Barcode trả phí của Odoo.

---

## 8. Smart Attendance — Chấm công

Hướng dẫn từng bước: [HUONG_DAN_SU_DUNG.md §21–25](./HUONG_DAN_SU_DUNG.md#phần-d--chấm-công-smart-attendance).

**Yêu cầu:** `hr` + `smart_attendance`; **không** cài `hr_attendance` Odoo. Mỗi NV cần **Related User** trên `hr.employee`.

---

## 9. Luồng nghiệp vụ tổng hợp

### 9.1. Nhập kho từ mua hàng (UC-KHO-01)

**Luồng qua PO (sản phẩm):**

```
Đề xuất mua → Duyệt → PO → Xác nhận PO → Stock Receipt (IN) → Validate → Tồn sản phẩm ↑
```

**Luồng tổng hợp (sản phẩm + linh kiện — khuyến nghị):**

```
Đề xuất mua → Duyệt → PO (tuỳ chọn) → Inbound Receipt (Products + Components) → Confirm Receipt
    → stock.picking (done) + smart.component.receipt (done)
```

### 9.2. Nhập linh kiện, lấy vật tư SX & gắn sản phẩm

```
Tạo Component → (tuỳ chọn) Track by Unit Code → Inbound Receipt / Component Receipt → tồn ↑
→ BOM trên sản phẩm → Production Pick List (lịch + MO) → tick Checked → Confirm Issue
→ Component Usage (ai lấy, lúc nào, bao nhiêu) → tồn linh kiện ↓
```

Chi tiết UC-KHO-02: [HUONG_DAN_SU_DUNG.md §7b](./HUONG_DAN_SU_DUNG.md#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02).

### 9.3. Cảnh báo & bổ sung tồn

```
Cấu hình Min Qty trên sản phẩm → Overview / Stock Alerts → Replenishment hoặc tạo đề xuất mua
```

### 9.4. Thiết bị từ đề xuất (UC-EQP)

```
Đề xuất Equipment → Duyệt (kể cả Giám đốc) → PO → Nhập kho → Tạo Equipment trong Maintenance
```

---

## 10. Xử lý sự cố thường gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|-------------|-------------|------------|
| `Tác vụ "536" không tồn tại` | Bookmark URL action cũ | Hard refresh; mở `/odoo/smart-inventory` hoặc app từ menu |
| `load_menus` lỗi 400 | Menu trỏ action đã xóa | Upgrade `smart_inventory`; chạy `fix_orphan_menu_action.xml` |
| HTML hiện dạng text trên màn trống | `action.help` chưa qua `markup()` | Đã sửa trong `stock_picking.py` + Overview JS — upgrade module |
| Stock Alerts = hàng nghìn | Mọi SP qty=0 bị coi Out | Chỉ cảnh báo khi có Min Qty / Critical — upgrade bản mới |
| Overview KPI = 0 | Không có phiếu Ready/Waiting | Bình thường nếu kho trống; tạo PO/nhập để có dữ liệu |
| Import NVLSX lỗi | Thiếu `openpyxl` | `pip install openpyxl` trong container |
| Menu Purchase không thấy | Thiếu quyền Purchase | Gán nhóm **Purchase User** / **Purchasing** |
| Giao diện lúc Anh lúc Việt | Chưa upgrade / chưa chọn `vi_VN` | Mục [2.5](#25-ngôn-ngữ-tiếng-việt); upgrade + hard refresh |
| Không thấy **Inbound Receipts** | Sai database (`odoo` thay vì `odoo_tutorial`) hoặc chưa upgrade | Đăng nhập **`odoo_tutorial`**; `docker restart odoo`; mục [2.1](#21-khởi-động) |
| Plugin / menu như bản cũ | Đang mở DB `odoo` hoặc cache trình duyệt | `db_name = odoo_tutorial` trong `odoo.conf` + Ctrl+Shift+R |
| Confirm Receipt lỗi validate | Thiếu tồn / quyền / serial | Kiểm tra log Odoo; đảm bảo user **Stock User** |
| Linh kiện không có trên phiếu IN | Đúng thiết kế | Dùng tab **Components** trên **Inbound Receipts** |
| Confirm Issue báo chưa tick checklist | Còn dòng chưa **Checked** | Tick hết tab Components trước Confirm |
| Không thấy **Production Pick List** | Chưa upgrade `smart_inventory` | `-u smart_inventory` + Ctrl+Shift+R |
| **Picked By** trống trên Usage cũ | Phiếu xác nhận trước bản 9.3.4 | Bản mới ghi user khi tick Checked / Confirm |

---

## 11. Cấu trúc thư mục addon

```
addons/
├── smart_inventory/
│   ├── models/
│   │   ├── smart_inbound_receipt.py   # Phiếu nhập tổng hợp
│   │   ├── smart_component_receipt.py  # Nhập linh kiện lẻ
│   │   ├── smart_component.py
│   │   ├── smart_component_issue.py    # Production Pick List + xuất linh kiện
│   │   ├── smart_component_usage.py    # Lịch sử: ai lấy, lúc nào, SL
│   │   └── stock_picking.py            # Liên kết IN ↔ phiếu tổng hợp
│   ├── views/smart_inbound_receipt_views.xml
│   ├── data/inbound_receipt_sequence.xml
│   ├── static/src/overview/            # Dashboard OWL
│   └── i18n/vi_VN.po
├── smart_procurement/        # Menu PO + security + i18n
├── smart_purchase_request/   # Đề xuất mua + NVLSX + i18n
├── smart_manufacturing/      # Menu MRP + Maintenance + i18n
├── smart_barcode/            # Quét mã trên stock.picking + i18n
├── smart_attendance/         # Chấm công + đơn nghỉ + systray OWL
└── hello_odoo/               # Demo
```

---

## 12. Phiên bản module (tham khảo)

| Module | Version |
|--------|---------|
| smart_inventory | 18.0.9.3.4 (manifest `9.3.4`) |
| smart_procurement | 18.0.1.0.1 |
| smart_purchase_request | 18.0.1.2.0 |
| smart_manufacturing | 18.0.1.0.0 |
| smart_barcode | 18.0.1.0.1 |
| smart_attendance | 18.0.2.2.1 (manifest `2.2.1`) |

---

## 13. Liên hệ & mở rộng

- **Nghiệp vụ / UC:** [inventory.md](./inventory.md)
- **Tác giả addon:** LongDevLor
- **Giấy phép:** LGPL-3

Khi bổ sung tính năng mới, cập nhật file này cùng version trong `__manifest__.py` của module tương ứng.
