# Hướng dẫn hệ thống Smart ERP (Odoo 18)

Tài liệu mô tả các chức năng đã triển khai, cách sử dụng và cấu hình cho dự án **odoo-tutorial**.

> **Tài liệu nghiệp vụ chi tiết (use case, vai trò):** xem [inventory.md](./inventory.md)

---

## 1. Tổng quan

| Hạng mục | Mô tả |
|----------|--------|
| **Nền tảng** | Odoo 18 Community |
| **Triển khai** | Docker Compose (`postgres` + `odoo`) |
| **URL mặc định** | http://localhost:8069 |
| **Database demo** | `odoo_tutorial` |
| **Addon tùy chỉnh** | `addons/smart_*` |

### 1.1. Các module addon

| Module | Tên hiển thị | Vai trò |
|--------|--------------|---------|
| `smart_inventory` | **Kho thông minh** | Ứng dụng chính: kho, linh kiện, tồn, dashboard |
| `smart_procurement` | Smart Procurement | Menu mua hàng + nhóm quyền phê duyệt |
| `smart_purchase_request` | Smart Purchase Request | Đề xuất mua / thiết bị + workflow |
| `smart_manufacturing` | Smart Manufacturing & Maintenance | Sản xuất + bảo trì (menu tích hợp) |
| `smart_barcode` | Smart Barcode | Quét mã vạch phiếu nhập (Community, miễn phí) |
| `hello_odoo` | Hello Odoo | Module demo (tùy chọn) |

### 1.2. Module Odoo chuẩn cần cài

- **Inventory** (`stock`)
- **Purchase** (`purchase`, `purchase_stock`)
- **Manufacturing** (`mrp`) — nếu dùng sản xuất
- **Maintenance** (`maintenance`) — nếu dùng thiết bị / bảo trì

---

## 2. Cài đặt và vận hành

### 2.1. Khởi động

```bash
cd /path/to/odoo-tutorial
docker compose up -d
```

- Odoo: cổng **8069**
- PostgreSQL: cổng **17083** (host) → 5432 (container)

### 2.2. Cập nhật module sau khi sửa code

```bash
docker exec odoo odoo -u smart_inventory,smart_procurement,smart_purchase_request,smart_manufacturing,smart_barcode -d odoo_tutorial --stop-after-init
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

---

## 3. Ứng dụng Kho thông minh (Smart Inventory)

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
| **Receipts** | Phiếu nhập kho |
| **Deliveries** | Lệnh giao hàng |
| **Internal** | Chuyển kho nội bộ |
| **Component Receipts** | **Nhập linh kiện** (tồn `smart.component`, không qua phiếu nhập sản phẩm) |

**Phân biệt nhập hàng:**

| Loại | Menu / thao tác | Tăng tồn |
|------|------------------|----------|
| **Sản phẩm Odoo** | Operations → **Receipts** (PO, quét mã sản phẩm) | `stock.quant` / sản phẩm |
| **Linh kiện Smart** | Operations → Components → **Component Receipts**, hoặc nút **Receive** trên form linh kiện | `smart.component` (số lượng hoặc mã đơn vị) |

Màn hình trống phiếu nhập sản phẩm hiển thị hướng dẫn tiếng Việt (không còn link cài Barcode trả phí của Odoo).

#### Điều chỉnh (Adjustments)

- **Physical Inventory** — Kiểm kê
- **Scrap** — Hủy / thanh lý

#### Mua hàng (Procurement)

Xem mục [4. Smart Procurement](#4-smart-procurement--đề-xuất-mua-hàng).

#### Linh kiện (Components)

| Menu | Mô tả |
|------|--------|
| **Component Categories** | Danh mục linh kiện (cây phân cấp) |
| **Component Usage** | Lịch sử sử dụng linh kiện |
| **Component Stock** | Tồn linh kiện (kanban + list) |
| **Component Units** | Mã đơn vị từng chi tiết (serial/unit code) |

**Mô hình linh kiện:**

- `smart.component` — Master linh kiện (tên, mã, danh mục, kho)
- `smart.component.unit` — Từng đơn vị vật lý (mã riêng, trạng thái tồn / đang dùng)
- `smart.component.usage` — Ghi nhận tiêu hao gắn sản phẩm / biến thể
- `smart.product.component.line` — BOM linh kiện trên sản phẩm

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

Module **không** tạo app riêng; bổ sung menu dưới **Operations → Procurement** và nhóm quyền.

### 4.1. Menu

| Menu | Mô tả |
|------|--------|
| **Purchase Requests** | Đề xuất mua / thiết bị |
| **Requests for Quotation** | Yêu cầu báo giá |
| **Purchase Orders** | Đơn mua hàng |
| **Vendors** | Nhà cung cấp |
| **Import NVLSX** | Import Excel NVLSX (wizard) |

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
4. Xác nhận PO trên Odoo chuẩn → nhận hàng → phiếu nhập kho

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
2. Tạo hoặc mở **phiếu nhập**
3. Trên form phiếu: **Scan Barcode**
4. Quét bằng đầu đọc USB hoặc gõ mã → **Add**
5. Lặp cho đến khi đủ dòng → **Validate** phiếu nhập

### 7.2. Lưu ý

- Chỉ hỗ trợ quy trình quét trên **phiếu kho** (`stock.picking`), không phải app Barcode enterprise.
- Bỏ qua gợi ý Odoo “Cài đặt ứng dụng mã vạch” trên màn hình trống — Smart Barcode đã thay thế cho nhu cầu cơ bản.

---

## 8. Luồng nghiệp vụ tổng hợp

### 8.1. Nhập kho từ mua hàng (UC-KHO-01)

```
Đề xuất mua → Duyệt → Tạo PO → Xác nhận PO → Phiếu nhập → Validate → Tăng tồn
```

### 8.2. Cảnh báo & bổ sung tồn

```
Cấu hình Min Qty trên sản phẩm → Overview / Stock Alerts → Replenishment hoặc tạo đề xuất mua
```

### 8.3. Linh kiện theo mã đơn vị

```
Tạo Component → bật Track by Unit Code → sinh Unit codes → gắn vào sản phẩm → ghi Usage khi lắp/tiêu hao
```

### 8.4. Thiết bị từ đề xuất (UC-EQP)

```
Đề xuất Equipment → Duyệt (kể cả Giám đốc) → PO → Nhập kho → Tạo Equipment trong Maintenance
```

---

## 9. Xử lý sự cố thường gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|-------------|-------------|------------|
| `Tác vụ "536" không tồn tại` | Bookmark URL action cũ | Hard refresh; mở `/odoo/smart-inventory` hoặc app từ menu |
| `load_menus` lỗi 400 | Menu trỏ action đã xóa | Upgrade `smart_inventory`; chạy `fix_orphan_menu_action.xml` |
| HTML hiện dạng text trên màn trống | `action.help` chưa qua `markup()` | Đã sửa trong `stock_picking.py` + Overview JS — upgrade module |
| Stock Alerts = hàng nghìn | Mọi SP qty=0 bị coi Out | Chỉ cảnh báo khi có Min Qty / Critical — upgrade bản mới |
| Overview KPI = 0 | Không có phiếu Ready/Waiting | Bình thường nếu kho trống; tạo PO/nhập để có dữ liệu |
| Import NVLSX lỗi | Thiếu `openpyxl` | `pip install openpyxl` trong container |
| Menu Purchase không thấy | Thiếu quyền Purchase | Gán nhóm **Purchase User** / **Purchasing** |

---

## 10. Cấu trúc thư mục addon

```
addons/
├── smart_inventory/          # App chính + dashboard + linh kiện
│   ├── models/
│   ├── views/
│   ├── static/src/overview/  # Dashboard OWL
│   └── i18n/vi_VN.po
├── smart_procurement/        # Menu PO + security groups
├── smart_purchase_request/   # Đề xuất mua + NVLSX import
├── smart_manufacturing/      # Menu MRP + Maintenance
├── smart_barcode/            # Wizard quét mã + i18n/vi_VN.po
└── hello_odoo/               # Demo
```

---

## 11. Phiên bản module (tham khảo)

| Module | Version |
|--------|---------|
| smart_inventory | 18.0.9.1.6 |
| smart_procurement | 18.0.1.0.1 |
| smart_purchase_request | 18.0.1.2.0 |
| smart_manufacturing | 18.0.1.0.0 |
| smart_barcode | 18.0.1.0.1 |

---

## 12. Liên hệ & mở rộng

- **Nghiệp vụ / UC:** [inventory.md](./inventory.md)
- **Tác giả addon:** LongDevLor
- **Giấy phép:** LGPL-3

Khi bổ sung tính năng mới, cập nhật file này cùng version trong `__manifest__.py` của module tương ứng.
