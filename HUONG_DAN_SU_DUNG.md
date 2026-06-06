# Hướng dẫn Smart ERP (Odoo 17 / 18)

Tài liệu thống nhất: **cài đặt**, **thao tác từng tính năng**, **phân quyền**, **xử lý lỗi**. Mỗi mục thao tác gồm: **menu**, **ai dùng**, **các bước**, **kết quả**, **lưu ý**.

| Tài liệu | Dùng khi |
|----------|----------|
| [CHUC_NANG_VA_LUONG.md](./CHUC_NANG_VA_LUONG.md) | Đánh giá sẵn sàng, luồng tổng hợp, module cần bật |
| [inventory.md](./inventory.md) | UC nghiệp vụ (UC-KHO-02 lấy vật tư SX, …) |
| [README.md](./README.md) | Khởi động Docker nhanh |

**Database:** `odoo_tutorial` · **URL:** http://localhost:8069

---

## Mục lục

### Phần 0 — Cài đặt & hệ thống
- [0.1 Tổng quan](#sec-0-1)
- [0.2 Cài đặt & vận hành](#sec-0-2)
- [0.3 Ngôn ngữ tiếng Việt](#sec-0-3)

### Kho thông minh
1. [Tổng quan kho (Overview)](#sec-1)
1b. [Quy ước tồn kho](#sec-1b)
2. [Phiếu nhập tổng hợp](#sec-2)
3. [Phiếu nhập stock Odoo](#sec-3)
4. [Nhập linh kiện lẻ](#sec-4)
5. [Danh mục & master linh kiện](#sec-5)
6. [BOM linh kiện trên sản phẩm](#sec-6)
7. [Xuất linh kiện (Component Issue)](#sec-7)
7b. [Lịch sản xuất — lấy vật tư & checklist](#sec-7b)
8. [Cảnh báo tồn & bổ sung](#sec-8)
9. [Giao hàng, chuyển nội bộ, kiểm kê, hủy](#sec-9)
10. [Kho mặc định theo user](#sec-10)

### Mua hàng
11. [Đề xuất mua — vật tư](#sec-11)
12. [Đề xuất mua — thiết bị](#sec-12)
13. [Đề xuất mua — dịch vụ](#sec-13)
14. [Đơn mua & nhận hàng từ PO](#sec-14)
15. [PO mua linh kiện (cột Component)](#sec-15)
16. [RFQ, Vendor, báo cáo mua](#sec-16)
17. [Import NVLSX](#sec-17)

### Khác
18. [Quét mã vạch phiếu nhập](#sec-18)
19. [Workflow yêu cầu sản xuất](#sec-19)
20. [Bảo trì & thiết bị](#sec-20)

### Chấm công
21. [Tổng quan nghiệp vụ chấm công](#sec-21)
22. [Thiết lập ban đầu](#sec-22)
23. [Cấu hình ca làm & quy tắc](#sec-23)
24. [Check-in / Check-out hàng ngày](#sec-24)
25. [Đơn nghỉ / muộn / về sớm](#sec-25)
26. [HR sửa ca & báo cáo](#sec-26)
27. [Phân quyền & menu chấm công](#sec-27)
28. [Xử lý sự cố chấm công](#sec-28)

### Tra cứu nhanh
- [Menu Vận hành — khi nào dùng gì?](#menu-van-hanh)
- [Bảng tra nhanh (1 dòng)](#bang-tra-nhanh)

### Phụ lục
- [A. Phân quyền](#phu-luc-a)
- [B. Model & menu tham khảo](#phu-luc-b)
- [C. Luồng nghiệp vụ tổng hợp](#phu-luc-c)
- [D. Xử lý sự cố](#phu-luc-d)
- [E. Cấu trúc addon](#phu-luc-e)
- [F. Phiên bản module](#phu-luc-f)

---

# Phần 0 — Cài đặt & hệ thống {#part-0}

## 0.1 Tổng quan {#sec-0-1}

| Hạng mục | Mô tả |
|----------|--------|
| **Nền tảng** | Odoo 17 hoặc 18 Community |
| **Triển khai** | Docker Compose (`postgres` + `odoo`) |
| **URL mặc định** | http://localhost:8069 |
| **Database bắt buộc** | **`odoo_tutorial`** (trong `config/odoo.conf`) |
| **Addon tùy chỉnh** | `addons/smart_*` |

### Module addon

| Module | Tên hiển thị | Vai trò |
|--------|--------------|---------|
| `smart_inventory` | **Kho thông minh** | Kho, linh kiện, phiếu nhập tổng hợp, Production Pick List, dashboard |
| `smart_procurement` | Smart Procurement | Menu mua hàng + nhóm quyền phê duyệt |
| `smart_purchase_request` | Smart Purchase Request | Đề xuất mua / thiết bị + workflow |
| `smart_manufacturing` | Smart Manufacturing & Maintenance | Sản xuất + bảo trì (menu tích hợp) |
| `smart_barcode` | Smart Barcode | Quét mã vạch phiếu nhập (Community) |
| `smart_attendance` | Smart Attendance | Chấm công trên `hr.employee` (không dùng `hr_attendance`) |
| `smart_hr` | Smart HR | **Deprecated** — dùng `hr` chuẩn |

### Module Odoo chuẩn cần cài

Bảng đầy đủ: [CHUC_NANG_VA_LUONG.md §2](./CHUC_NANG_VA_LUONG.md).

- **Inventory** (`stock`), **Purchase** (`purchase`, `purchase_stock`)
- **Employees** (`hr`) — bắt buộc cho Smart Attendance
- **Manufacturing** (`mrp`), **Maintenance** (`maintenance`) — nếu dùng SX / thiết bị

**Điều kiện trước khi thao tác:** Cài đủ module Odoo + addon `smart_*`; gán **kho mặc định** cho từng user ([mục 10](#sec-10)); phân quyền theo [Phụ lục A](#phu-luc-a).

---

## 0.2 Cài đặt & vận hành {#sec-0-2}

### Khởi động

```bash
cd /path/to/odoo-manager
docker compose up -d
docker restart odoo   # sau khi đổi config/odoo.conf
```

- Odoo: cổng **8069**
- PostgreSQL: cổng **17083** (host) → 5432 (container)

> **Quan trọng:** Addon Smart chỉ cài trên **`odoo_tutorial`**. DB tên `odoo` không có `smart_inventory` → menu **Phiếu nhập tổng hợp** sẽ không xuất hiện.

**Kiểm tra module:**

```bash
docker exec odoo-postgres psql -U odoo -d odoo_tutorial -tAc \
  "SELECT name, state, latest_version FROM ir_module_module WHERE name='smart_inventory';"
```

Kết quả mong đợi: `smart_inventory|installed|18.0.9.4.0`

### Cập nhật module sau khi sửa code

```bash
docker exec odoo odoo -u smart_inventory,smart_procurement,smart_purchase_request,smart_manufacturing,smart_barcode,smart_attendance -d odoo_tutorial -c /etc/odoo/odoo.conf --stop-after-init
docker restart odoo
```

Chỉ một module:

```bash
docker exec odoo odoo -u smart_inventory -d odoo_tutorial --stop-after-init
docker restart odoo
```

### Trình duyệt

- Sau upgrade hoặc đổi JS/CSS: **Ctrl+Shift+R** (hard refresh).
- Overview: http://localhost:8069/odoo/smart-inventory

### Cấu hình Docker

| File | Nội dung |
|------|----------|
| `docker-compose.yml` | Container, volume `./addons` → `/mnt/extra-addons` |
| `config/odoo.conf` | DB, `addons_path` |

---

## 0.3 Ngôn ngữ tiếng Việt {#sec-0-3}

1. **Settings → Languages** → cài / kích hoạt **Vietnamese**
2. User: **Preferences → Language** → **Tiếng Việt**
3. Upgrade module để nạp `i18n/vi_VN.po`:

```bash
docker exec odoo odoo -u smart_inventory,smart_barcode,smart_purchase_request,smart_procurement,smart_manufacturing,smart_hr,smart_attendance -d odoo_tutorial --stop-after-init
docker restart odoo
```

4. **Ctrl+Shift+R** trên trình duyệt

---

# Phần A — Kho thông minh {#part-a}

## 1. Tổng quan kho (Overview) {#sec-1}

| | |
|--|--|
| **Menu** | **Kho thông minh** → mở app (màn đầu) hoặc `/odoo/smart-inventory` |
| **Ai dùng** | Thủ kho, quản lý kho |
| **Quyền** | Stock User trở lên |

**Các bước**

1. Mở app **Kho thông minh**.
2. Xem **KPI** (Cần nhập, Cần giao, Đang chờ, Trễ hạn, Cảnh báo tồn) — mỗi thẻ có **dòng chi tiết** bên dưới (vd. `4 Sẵn sàng · 0 Đang chờ`, `4 Phiếu nhập · 5 Lệnh giao`). Bấm thẻ để mở danh sách lọc sẵn.
3. Xem **Chứng từ Smart đang chờ** — phiếu nhập tổng hợp / lấy vật tư SX / xuất linh kiện (Draft / Partial).
4. Dùng **Truy cập nhanh**: Sản phẩm, Linh kiện, Bổ sung tồn, Kiểm kê.
5. Phần **Phiếu chuyển kho Odoo**: mỗi thẻ hiển thị 4 cột **Sẵn sàng · Đang chờ · Trễ hạn · Phiếu đang mở** → **Mở**.

**Kết quả:** Nắm tình trạng phiếu và tồn; điều hướng nhanh tới chức năng con.

**Lưu ý:** KPI và chứng từ Smart lọc theo **kho mặc định** user ([§10](#sec-10)). Cảnh báo tồn chỉ đếm SP đã đặt **Min Qty** hoặc **Critical**. Đọc [§1b](#sec-1b) để hiểu quy ước tồn.

---

## 1b. Quy ước tồn kho {#sec-1b}

> **Mục đích:** giải thích **tồn kho là gì** trong Smart ERP, **hai sổ tồn** song song, **cột số liệu** trên màn hình, **khi nào tăng/giảm**, và **cách đọc** Incoming / Outgoing / Available. Đọc mục này trước [§2](#sec-2)–[§9](#sec-9).

### 1b.1. Hai loại hàng — hai sổ tồn độc lập {#sec-1b-1}

Hệ thống quản lý **hai loại tồn không quy đổi lẫn nhau**:

| Loại | Model Odoo | Ví dụ | Nơi lưu tồn thực | Menu tra cứu |
|------|------------|-------|------------------|--------------|
| **Sản phẩm Odoo** | `product.product` (type = storable/consu theo cấu hình) | Thép, thùng carton, thành phẩm lưu kho | `stock.quant` — tồn theo **kho / vị trí** Odoo | **Products**, **Stock Receipts**, **Deliveries** |
| **Linh kiện Smart** | `smart.component` | Ốc, vít, sensor, board điện tử | Trường `qty_on_hand` (bulk) hoặc bảng `smart.component.unit` (seri) — **một master linh kiện gắn một kho** | **Component Stock**, **Component Units** |

**Quy ước quan trọng**

- Linh kiện Smart **không** nằm trong phiếu `stock.picking` Odoo chuẩn — nhập/xuất qua **Inbound Receipts**, **Component Receipts**, **Component Issues** / **Production Pick List**.
- Mỗi linh kiện có thể có **sản phẩm mua hàng phụ** (`Purchase Product` trên form linh kiện): dùng trên PO, **không** tăng tồn Odoo khi nhập linh kiện — tồn thực nằm ở `smart.component`.
- BOM **Odoo MRP** (nguyên liệu SP) và BOM **linh kiện Smart** (tab Components trên SP) là **hai danh sách khác nhau** — trừ tồn qua hai luồng khác nhau ([§19](#sec-19)).

### 1b.2. Kho vật lý & phạm vi tồn {#sec-1b-2}

| Khái niệm | Model / trường | Quy ước |
|-----------|----------------|---------|
| **Kho Odoo** | `stock.warehouse` | SP Odoo tồn theo kho + location (Stock, Input, Output…) |
| **Kho Smart** | `warehouse_id` trên `smart.component`, phiếu nhập/xuất | Mỗi **master linh kiện** thuộc **một kho**; mã nội bộ (`code`) **duy nhất trong cùng kho** |
| **Kho mặc định user** | `smart_default_warehouse_id` trên user ([§10](#sec-10)) | Tự điền khi tạo linh kiện/phiếu mới; lọc dữ liệu theo kho user |
| **Kho tính cảnh báo SP** | `smart_warehouse_id` trên sản phẩm | Cột **On Hand (Warehouse)** / trạng thái Low/Out chỉ tính tại kho này |

**Lưu ý:** Linh kiện Smart **chưa hỗ trợ** chuyển kho nội bộ qua menu **Internal Transfers** Odoo. Muốn “chuyển” linh kiện sang kho khác: tạo master linh kiện mới ở kho đích (hoặc quy trình nội bộ riêng) — không có phiếu chuyển tự động.

### 1b.3. Bảng thuật ngữ — cột tồn trên màn hình {#sec-1b-3}

#### Sản phẩm Odoo (`product.product`)

| Tên trên form (VI/EN) | Trường kỹ thuật | Ý nghĩa |
|------------------------|-----------------|----------|
| **On Hand** / Tồn kho | `qty_available` (Odoo) | Tồn khả dụng Odoo (theo context kho nếu có) |
| **On Hand (Warehouse)** | `smart_qty_available` | Tồn tại **kho Smart** đã gán (`smart_warehouse_id`) |
| **Min Qty** | `smart_min_qty` | Ngưỡng dưới → cảnh báo **Low Stock** |
| **Max Qty** | `smart_max_qty` | Ngưỡng trên → cảnh báo **Overstock** |
| **Critical** | `smart_is_critical` | Hàng quan trọng — luôn theo dõi cảnh báo |
| **Stock Status** | `smart_stock_status` | `ok` / `low` / `out` / `over` — chỉ khi đã cấu hình ngưỡng ([§8](#sec-8)) |

**Công thức trạng thái SP** (khi đã bật theo dõi):

```
qty = smart_qty_available (tại smart_warehouse_id)
out  → qty ≤ 0
low  → 0 < qty < smart_min_qty
over → smart_max_qty > 0 và qty > smart_max_qty
ok   → còn lại
```

#### Linh kiện Smart (`smart.component`)

| Tên trên form | Trường kỹ thuật | Ý nghĩa |
|---------------|-----------------|----------|
| **On Hand** / Hiện có | `qty_on_hand_stock` (computed) | Tồn **thực tế** hiện tại |
| **Available** / Có thể sử dụng | `qty_available` (computed) | On Hand − Outgoing (≥ 0) |
| **Incoming** / Nhập dự kiến | `qty_incoming` (computed) | SL trên phiếu nhập **Draft** chưa Confirm |
| **Outgoing** / Xuất dự kiến | `qty_outgoing` (computed) | SL **đã “giữ chỗ”** chưa trừ tồn |
| **Quantity On Hand** | `qty_on_hand` (stored) | Tồn bulk — **chỉ dùng khi không theo seri** |
| **Units In Stock** | `unit_in_stock_count` | Số mã seri trạng thái **In Stock** |
| **Unit Cost** | `standard_price` | Giá vốn đơn vị (nhập tay trên linh kiện) |
| **Total Value** | `inventory_value` | `Unit Cost × On Hand` |
| **Packages Left** | `package_count` | Làm tròn lên: `On Hand ÷ Qty per Package` (bulk) |

**Công thức On Hand thực tế**

```
Nếu Track by Unit Code = bật:
    On Hand = số lượng unit có state = in_stock

Nếu Track by Unit Code = tắt:
    On Hand = qty_on_hand (số thập phân bulk)
```

**Công thức Available / Incoming / Outgoing**

```
Available = max(0, On Hand − Outgoing)

Outgoing = Σ SL trên BOM SP (smart.product.component.line)
           chưa Issued, chưa gắn dòng phiếu Draft
         + Σ SL trên dòng phiếu xuất (smart.component.issue.line)
           thuộc phiếu Issue ở trạng thái Draft

Incoming = Σ SL trên dòng Components tab Inbound Receipt (Draft)
         + Σ quantity trên Component Receipt (Draft)
```

> **Partial pick:** phiếu xuất ở trạng thái **Partially Picked** — dòng **chưa** Confirm **không** còn tính vào Outgoing (chỉ phiếu **Draft** mới giữ chỗ). Plan nhiều ca lấy hàng: sau lần Confirm một phần, phần còn lại **không** block Available nữa.

#### Mã seri (`smart.component.unit`)

| Trạng thái | Ý nghĩa | Ảnh hưởng On Hand |
|------------|---------|-------------------|
| **In Stock** | Trong kho, chưa xuất | +1 đơn vị On Hand |
| **In Use** | Đã xuất / gắn SP | Không còn in_stock |
| **Damaged** | Hỏng (master data) | Không tính tồn khả dụng |
| **Scrapped** | Thanh lý | Không tính tồn khả dụng |

Mỗi `unit_code` **duy nhất** trong phạm vi một linh kiện.

### 1b.4. Hai chế độ theo dõi linh kiện {#sec-1b-4}

| | **Bulk (không seri)** | **Theo mã đơn vị (seri)** |
|--|----------------------|---------------------------|
| **Cấu hình** | Bỏ tick **Track by Unit Code** | Tick **Track by Unit Code** (mặc định) |
| **Tồn lưu ở** | `qty_on_hand` | Bản ghi `smart.component.unit` |
| **Nhập** | Nhập **Quantity** (số thập phân OK) | Nhập **Unit Codes** — mỗi mã một dòng → tạo unit `in_stock` |
| **Xuất** | Nhập **Quantity** trên dòng phiếu | Chọn / gõ **Unit Codes** — chỉ xuất mã đang `in_stock` |
| **Đóng gói** | **Qty per Package** → **Packages Left** | Không dùng package count |
| **Ví dụ** | 500 con ốc M4 | 15 sensor — mỗi sensor một mã SN |

**Không chuyển đổi tự động** giữa bulk và seri sau khi đã có tồn — chọn đúng chế độ khi tạo master linh kiện.

### 1b.5. Khi nào tồn tăng / giảm {#sec-1b-5}

#### Tồn linh kiện Smart

| Sự kiện | Chứng từ | Trạng thái phiếu | Tồn thay đổi |
|---------|----------|------------------|--------------|
| Nhập hàng (kèm SP) | **Inbound Receipts** → tab Components | **Confirm Receipt** → Done | **↑** ngay |
| Nhập linh kiện lẻ | **Component Receipts** | **Confirm Receipt** → Done | **↑** ngay |
| Nhập nhanh từ master | Nút **Receive** trên form linh kiện | Confirm → Done | **↑** (cùng logic CPR) |
| Xuất / lấy vật tư | **Component Issues** / **Production Pick List** | **Confirm Picked Lines** hoặc **Confirm All** → Partial/Done | **↓** từng dòng đã Confirm |
| Hoàn tồn | **Reverse** trên phiếu nhập/xuất Done/Partial | → Cancel | **↓ nhập** hoặc **↑ xuất** (đảo ngược) |
| Hủy phiếu Draft | **Cancel** | Draft/Partial (chưa pick hết) | **Không** đổi tồn (chỉ bỏ giữ chỗ Outgoing) |

**Thời điểm trừ tồn linh kiện:** **không** phải lúc tick **Checked** — chỉ khi bấm **Confirm**. Tick Checked chỉ ghi **Picked By / Picked At** (audit).

**Sau mỗi lần trừ/cộng:** hệ thống ghi **`smart.component.usage`** với **Qty On Hand After** = tồn ngay sau giao dịch.

#### Tồn sản phẩm Odoo

| Sự kiện | Chứng từ | Thao tác | Tồn |
|---------|----------|----------|-----|
| Nhập mua | **Inbound** tab Products / **Stock Receipts** | Validate picking IN | **↑** `stock.quant` |
| Giao khách | **Deliveries** | Validate picking OUT | **↓** |
| Chuyển nội bộ | **Internal Transfers** | Validate | ↓ nguồn, ↑ đích |
| Kiểm kê | **Physical Inventory** | Apply | Điều chỉnh theo đếm thực tế |
| Thanh lý | **Scrap** | Validate | **↓** |
| Sản xuất MO | **Manufacturing Orders** | Produce / Done | NVL **↓**, thành phẩm **↑** |

### 1b.6. Trạng thái phiếu & ảnh hưởng tồn {#sec-1b-6}

#### Phiếu nhập linh kiện (`smart.component.receipt` / dòng Inbound Components)

| Trạng thái | Tồn On Hand | Incoming |
|------------|-------------|----------|
| **Draft** | Chưa đổi | Có (+SL trên phiếu) |
| **Done** | Đã tăng | Không |
| **Cancelled** (Reverse) | Đã giảm lại (nếu reverse thành công) | Không |

#### Phiếu xuất linh kiện (`smart.component.issue`)

| Trạng thái | Tồn On Hand | Outgoing |
|------------|-------------|----------|
| **Draft** | Chưa đổi | Có (+SL các dòng) |
| **Partially Picked** | Giảm **từng phần** (dòng đã Confirm) | **Không** (chỉ Draft giữ chỗ) |
| **Done** | Giảm hết | Không |
| **Cancelled** | Khôi phục nếu **Reverse** | Không |

**Issue Type** (Assembly / Production / Internal / Scrap): **cùng quy tắc tồn** — khác nhau ở nghiệp vụ & báo cáo (MO, audit…), không khác cách trừ tồn.

### 1b.7. Hoàn tác, hủy, kiểm kê — chọn đúng cách {#sec-1b-7}

| Tình huống | Cách xử lý | Ai làm |
|------------|------------|--------|
| Nhập/xuất linh kiện **nhầm đã Confirm** | **Reversal Reason** → **Reverse** trên đúng phiếu Smart | Stock Manager |
| Phiếu xuất **Draft** chưa cần | **Cancel** | Stock User |
| Seri đã xuất, không reverse được nhập | Reverse báo lỗi *unit already issued* | Xử lý nghiệp vụ (xuất trả / scrap…) |
| Lệch tồn **sản phẩm Odoo** không rõ phiếu | **Physical Inventory** ([§9](#sec-9)) | Thủ kho / KT |
| Lệch tồn **linh kiện Smart** | **Không** có kiểm kê riêng — ưu tiên Reverse phiếu sai; nếu mất hàng thực tế: **Component Issue** loại Scrap + điều chỉnh master (quy trình nội bộ) |
| Muốn “sửa số lượng” trên phiếu Done | **Không** sửa trực tiếp — **Reverse** rồi tạo phiếu mới | Stock Manager |

**Reverse nhập linh kiện (bulk):** chỉ khi `qty_on_hand ≥ số lượng phiếu nhập`.  
**Reverse nhập seri:** chỉ khi mọi mã trên phiếu vẫn `in_stock`.

### 1b.8. Cảnh báo & bổ sung tồn {#sec-1b-8}

| Đối tượng | Có cảnh báo Min/Max? | Cách bổ sung |
|-----------|----------------------|--------------|
| **Sản phẩm Odoo** | Có — [§8](#sec-8), KPI Overview | **Replenishment** → Purchase Request |
| **Linh kiện Smart** | **Chưa** có auto reorder / Stock Alerts | Mua qua PO (cột Component) → nhập kho; theo dõi thủ công **Component Stock** |

Dashboard **Cảnh báo tồn** chỉ phản ánh **sản phẩm Odoo** đã cấu hình ngưỡng — **không** bao gồm linh kiện Smart.

### 1b.9. Sơ đồ luồng tồn (tóm tắt) {#sec-1b-9}

```mermaid
flowchart LR
    subgraph in [Tăng tồn linh kiện]
        PO[PO / nhập tay]
        INB[Inbound tab Components]
        CPR[Component Receipts]
        PO --> INB
        PO --> CPR
        INB -->|Confirm| OH[(On Hand Smart)]
        CPR -->|Confirm| OH
    end
    subgraph hold [Giữ chỗ chưa trừ]
        BOM[BOM SP chưa Issued]
        DRAFT[Issue Draft]
        BOM --> OUTG[Outgoing]
        DRAFT --> OUTG
        OUTG --> AVAIL[Available = OH − Outgoing]
    end
    subgraph out [Giảm tồn linh kiện]
        PICK[Tick Checked]
        CFM[Confirm Picked / Confirm All]
        USG[Component Usage]
        PICK --> CFM
        CFM --> OH
        CFM --> USG
    end
    OH --> AVAIL
```

### 1b.10. Tra cứu nhanh — “Tôi cần xem gì?” {#sec-1b-10}

| Câu hỏi | Xem ở đâu |
|---------|-----------|
| Linh kiện X còn bao nhiêu? | **Component Stock** → cột **On Hand** / **Available** |
| Còn bao nhiêu **thực sự lấy được**? | **Available** (đã trừ Outgoing) |
| Hàng đang chờ nhập? | **Incoming** + phiếu Inbound/CPR **Draft** |
| Hàng đang bị “giữ” trên phiếu Draft? | **Outgoing** + phiếu Issue **Draft** |
| Ai lấy, lúc nào, bao nhiêu? | **Component Usage** — **Picked By**, **Date**, **Qty On Hand After** |
| Từng mã seri còn trong kho? | **Component Units** — filter **In Stock** |
| SP Odoo còn bao nhiêu tại kho A? | Form SP → **On Hand (Warehouse)** (cần gán `smart_warehouse_id`) |
| BOM SP đã xuất linh kiện chưa? | Form SP → tab Components → cột **Issued** |

### 1b.11. Câu hỏi thường gặp {#sec-1b-11}

**Vì sao PO nhận linh kiện mà tồn Odoo không tăng?**  
Đúng thiết kế — PO gắn **Purchase Product** phụ; tồn thực tăng khi **Confirm** phiếu nhập tab **Components**, không qua `stock.quant`.

**Vì sao Available < On Hand?**  
Có **Outgoing**: BOM SP chưa xuất hoặc phiếu xuất **Draft** đang giữ SL.

**Tick Checked rồi mà tồn chưa giảm?**  
Checked chỉ ghi audit — phải **Confirm Picked Lines** hoặc **Confirm All**.

**Confirm MO rồi mà linh kiện Smart chưa trừ?**  
MO Odoo chỉ xử lý NVL `product.product` — linh kiện Smart trừ qua **Production Pick List** ([§19](#sec-19)).

**Một linh kiện có thể thuộc hai kho?**  
Không — mỗi bản ghi `smart.component` một `warehouse_id`. Cần hai kho → tạo **hai master** (mã có thể giống nhau nếu khác kho).

---

## 2. Phiếu nhập tổng hợp (Inbound Receipts) {#sec-2}

| | |
|--|--|
| **Menu** | **Kho thông minh → Operations → Transfers → Inbound Receipts** |
| **Ai dùng** | Thủ kho |
| **Quyền** | Stock User / Warehouse Operator |

**Các bước**

1. **New**.
2. Điền **Nhập từ** (NCC), **Tham chiếu NCC**, **Chứng từ gốc**, **Kho**, **Loại thao tác** (incoming), **Vị trí** nguồn/đích, ngày, người phụ trách.
3. *(Tuỳ chọn)* Chọn **Đơn mua** đã Confirm → hệ thống load dòng SP và linh kiện từ PO.
4. Tab **Products**: thêm sản phẩm Odoo + **Số lượng**.
5. Tab **Components**: thêm linh kiện Smart:
   - Không theo seri: nhập **Qty (bulk)**.
   - Theo mã seri: mỗi dòng một **Mã seri** (Qty tự đếm).
6. Kiểm tra lại số lượng → **Confirm Receipt**.
7. *(Tuỳ chọn)* **Print** → PDF; hoặc stat **Stock Receipt** / **Components** để xem chứng từ con.

**Kết quả**

| Tab | Hệ thống |
|-----|----------|
| Products | Tạo & **validate** phiếu `stock.picking` IN → tồn SP tăng |
| Components | Tạo & xác nhận `smart.component.receipt` → tồn linh kiện tăng |
| Cả hai | Một phiếu `INB/YYYY/xxxxx` trạng thái **Done** |

**Lưu ý**

- **Confirm Receipt** — kiểm tra kỹ trước khi bấm; nếu sai dùng **Reverse** (Stock Manager + **Reversal Reason**) — [§1b.7](#sec-1b-7).
- Linh kiện **không** chọn trong dropdown Sản phẩm trên phiếu IN Odoo.
- Sau Confirm, **không cần** quét barcode trên IN (đã validate).

---

## 3. Phiếu nhập stock Odoo {#sec-3}

| | |
|--|--|
| **Menu** | **Operations → Transfers → Stock Receipts (Odoo)** |
| **Ai dùng** | Thủ kho |
| **Khi nào dùng** | Chỉ nhập **sản phẩm** từ PO; hoặc cần quét mã trước khi validate |

**Các bước**

1. Tạo từ **PO** (Confirm PO → phiếu IN tự sinh) hoặc **New** thủ công.
2. Kiểm tra dòng move, số lượng.
3. *(Tuỳ chọn)* **Scan Barcode** — thêm SP theo mã (mục [18](#sec-18)).
4. **Validate** phiếu IN.

**Kết quả:** Tồn `stock` tăng; **không** nhập linh kiện Smart.

---

## 4. Nhập linh kiện lẻ (Component Receipts) {#sec-4}

| | |
|--|--|
| **Menu** | **Operations → Components → Component Receipts** (hoặc tương đương trong nhóm Linh kiện) |
| **Ai dùng** | Thủ kho |
| **Khi nào dùng** | Chỉ nhập linh kiện, không có sản phẩm trên cùng phiếu |

**Các bước**

1. **New**.
2. Chọn **Component**, **Kho**, ngày.
3. Nhập **Quantity** (bulk) **hoặc** **Unit Codes** (mỗi mã một dòng).
4. **Confirm Receipt** (nút xác nhận nhập trên form).

**Kết quả:** Tồn linh kiện tăng; mã `CPR/…`.

*(Trên form **Components** (master linh kiện), nút thống kê **Receive** mở wizard nhập nhanh — cùng nghiệp vụ, khác màn hình.)*

**Lưu ý:** Nếu đã dùng **Inbound Receipts** tab Components thì không cần tạo CPR thủ công trùng.

---

## 5. Danh mục & master linh kiện {#sec-5}

### 5.1. Danh mục linh kiện {#sec-5-1}

| | |
|--|--|
| **Menu** | **Products → Component Categories** hoặc **Operations → Components → Component Categories** |
| **Ai dùng** | Quản lý kho / master data |

**Các bước:** **New** → tên, cha/con (cây phân cấp) → **Save**.

### 5.2. Tạo linh kiện (master) {#sec-5-2}

| | |
|--|--|
| **Menu** | **Products → Components** |
| **Ai dùng** | Quản lý kho |

**Các bước**

1. **New**.
2. Điền **Tên**, **Mã**, **Danh mục**, **Kho** (hoặc dùng kho mặc định user).
3. Tick **Theo dõi theo mã đơn vị** nếu quản lý từng serial/chi tiết.
4. *(Lần đầu mua qua PO)* **Link PO Product** — gắn sản phẩm mua hàng phụ trên Odoo.
5. **Save**.

**Kết quả:** Linh kiện xuất hiện trên phiếu nhập, PO (cột Component), BOM sản phẩm.

### 5.3. Xem tồn linh kiện {#sec-5-3}

| | |
|--|--|
| **Menu** | **Component Stock** |

Xem các cột tồn: **On Hand**, **Available**, **Incoming**, **Outgoing**, **Total Value**. Ý nghĩa từng cột và công thức: [§1b.3](#sec-1b-3).

**Đọc nhanh:** **Available** = số thực tế có thể xuất ngay; **Incoming** = hàng trên phiếu nhập Draft; **Outgoing** = hàng đang giữ trên phiếu xuất Draft hoặc BOM SP chưa Issued.

### 5.4. Mã đơn vị (serial) {#sec-5-4}

| | |
|--|--|
| **Menu** | **Component Units** |

Danh sách từng mã; trạng thái in stock / đã xuất. Tạo khi nhập có mã seri hoặc khởi tạo dữ liệu.

---

## 6. BOM linh kiện trên sản phẩm {#sec-6}

| | |
|--|--|
| **Menu** | **Products → Products** → mở sản phẩm |
| **Tab** | **Components** (trên form sản phẩm / variant) |
| **Ai dùng** | Kỹ thuật / kho |

**Các bước**

1. Mở **sản phẩm** (template hoặc variant).
2. Tab linh kiện: **Add a line** → chọn **Component**, **Số lượng** cần cho một SP.
3. Nếu linh kiện theo seri: chọn **Unit code(s)** trên dòng BOM (trước khi xuất).
4. **Save**.

**Kết quả:** Dòng BOM (`smart.product.component.line`) — dùng khi **Create Component Issue**.

**Lưu ý:** Cột **Issued** = đã xuất hết qua phiếu issue.

---

## 7. Xuất linh kiện (Component Issue) {#sec-7}

| | |
|--|--|
| **Menu** | **Operations → Transfers → Component Issues** hoặc **Operations → Components → Component Issues** |
| **Ai dùng** | Thủ kho / sản xuất |
| **Quyền** | Stock User |

**Bắt buộc trước Confirm:** Tab **Components** — tick **Checked** cho **từng dòng** (mọi **Issue Type**: Assembly, Production, Internal, Scrap). Còn dòng chưa tick → lỗi *"Check all material lines on the pick list before confirming"*.

**Khi tick Checked:** hệ thống ghi **Picked By** + **Picked At** trên từng dòng (= user đang đăng nhập).

**Khi Confirm:** **Confirmed By** (= user bấm Confirm); **Done Date** = thời điểm trừ tồn.

### Cách A — Từ sản phẩm (khuyến nghị)

1. Mở **sản phẩm** → tab **Components** ([mục 6](#sec-6)).
2. Linh kiện theo seri: chọn **Unit code(s)** trên BOM **trước** — nếu thiếu, **Create Component Issue** báo lỗi.
3. **Create Component Issue** — phiếu **Draft** + dòng từ BOM chưa xuất (mặc định **Assembly**).
4. Kiểm tra **Kho**, số lượng; seri: **Unit Codes** trên dòng phiếu (có thể bổ sung/sửa tại đây).
5. Tick **Checked** từng dòng đã lấy đủ vật tư.
6. **Confirm Issue**.

### Cách B — Tạo thủ công

1. **Component Issues → New** (loại **Production**: dùng menu **Production Pick List** — [mục 7b](#sec-7b)).
2. Chọn **Issue Type**, **Kho**, SP (tuỳ chọn); **Production:** điền **Production Order**, **Scheduled Date**.
3. Tab **Components:** thêm **Component**, **Quantity** hoặc **Unit Codes** (mỗi mã một dòng nếu theo seri).
4. Tick **Checked** từng dòng.
5. **Confirm Issue**.

**Kết quả:** Tồn linh kiện giảm; sinh **Component Usage**; phiếu **Done** (không reset draft).

**Lưu ý**

- Thiếu tồn hoặc mã seri không **in stock** → lỗi khi Confirm.
- **Print** trên phiếu Draft để in checklist giấy.
- Tạo issue từ sản phẩm cần **kho mặc định user** ([mục 10](#sec-10)).
- Workflow yêu cầu sản xuất (MO → Pick List → Done): [§19](#sec-19). Thao tác Pick List chi tiết: [§7b](#sec-7b).

---

## 7b. Lịch sản xuất — lấy vật tư & checklist (UC-KHO-02) {#sec-7b}

> **Workflow đầy đủ** (MO → Pick List → hoàn thành SX): [§19 Workflow yêu cầu sản xuất](#sec-19). Mục này mô tả **thao tác chi tiết** trên Production Pick List.

| | |
|--|--|
| **Menu** | **Operations → Transfers → Production Pick List** (hoặc **Components → Production Pick List**) |
| **Model** | Phiếu xuất linh kiện loại **Production** (`smart.component.issue`) |
| **Quản đốc / kế hoạch** | Tạo phiếu, gắn MO, **Load from MO**, đặt lịch |
| **Nhân viên lấy hàng** | Tick **Checked** từng dòng (ghi **Picked By** + **Picked At**) → **Confirm Picked Lines** / **Confirm All** |
| **Quyền** | Stock User |

**Quy tắc Confirm:** Cùng [mục 7](#sec-7) — tick **Checked** hết dòng trước **Confirm All**; form hiển thị tiến độ **Checklist** (vd. `3/5`). Có module `smart_manufacturing`: chọn **Manufacturing Order** → **Load from MO** (tự điền Production Order + BOM linh kiện × SL MO).

### Luồng tổng quát

```
Lệnh sản xuất (MO) → Tạo Production Pick List (draft)
→ Đặt ngày lịch + mã MO + danh sách vật tư/SL
→ NV lên kho: tick Checked từng dòng → Confirm Issue
→ Trừ tồn linh kiện + ghi Usage (ai lấy, lúc nào, bao nhiêu)
```

### Bước 1 — Quản đốc đặt lịch & lập danh sách vật tư

1. **Production Pick List → New** (mặc định loại **Production**).
2. *(Khuyến nghị)* Chọn **Manufacturing Order** → **Load from MO** — tự điền mã MO, SP, kho và dòng linh kiện từ BOM Smart × SL MO.
3. **Scheduled Date** — thời điểm dự kiến sản xuất / lấy vật tư.
4. **Production Order** — mã lệnh sản xuất (tự điền từ MO hoặc gõ tay nếu không có MO Odoo).
5. **Product Template / Variant** — thành phẩm cần lắp (tuỳ chọn).
6. **Warehouse** — kho xuất.
7. Tab **Components** — kiểm tra / chỉnh **vật tư** + **số lượng** (+ **mã seri** nếu linh kiện theo đơn vị).

**Cách nhanh từ BOM:** mở **sản phẩm** → **Create Component Issue** → đổi **Issue Type** = **Production**, điền **Production Order** và **Scheduled Date**.

7. **Save** — phiếu ở trạng thái **Draft** (chưa trừ tồn).

### Bước 2 — Checklist khi nhân viên lấy vật tư

1. Nhân viên (thợ sản xuất / thủ kho) **đăng nhập Odoo bằng tài khoản của mình**.
2. Mở phiếu **Draft** tương ứng lịch/MO.
3. Tab **Components** — đối chiếu thực tế:
   - Cột **Checked** — bật tick từng dòng đã lấy đủ vật tư & đúng số lượng.
   - Mỗi lần tick → hệ thống lưu **Picked By** (user hiện tại) và **Picked At** (thời điểm tick).
   - Linh kiện theo seri: điền **Unit Codes** (mỗi mã một dòng) trước khi tick.
4. Kiểm tra tiến độ **Checklist** trên form (vd. `4/4` = đủ).
5. **Confirm Picked Lines** — xác nhận **chỉ các dòng đã tick** (trạng thái **Partially Picked** nếu còn dòng chưa lấy).
6. **Confirm All** — khi tick hết tất cả dòng → trừ tồn một lần (**Done**).

**Hệ thống chặn** nếu còn dòng chưa tick: *"Check all material lines on the pick list before confirming"*.

### Bước 3 — Kết quả sau Confirm

| Thông tin | Ghi ở đâu |
|-----------|-----------|
| **Vật tư nào** | Dòng phiếu + **Component Usage** → cột Component |
| **Số lượng** | Cột Quantity / số mã seri |
| **Ai lấy** | **Picked By** trên từng dòng (khi tick Checked) và **Component Usage** |
| **Thời điểm** | **Picked At** trên dòng; **Date** trên Usage; **Done Date** = lúc Confirm |
| **Ai xác nhận trừ tồn** | **Confirmed By** trên phiếu |
| **Lệnh SX** | **Production Order** |
| **Tồn sau xuất** | **Qty On Hand After** trên Usage |

### Bước 4 — Kiểm tra & đối soát (checklist hoàn tất)

| # | Kiểm tra | Cách xem |
|---|----------|----------|
| 1 | Phiếu đã **Done**? | Production Pick List → filter **Done** |
| 2 | Đủ dòng vật tư? | So `line_count` / tab Components |
| 3 | Tồn đã giảm? | **Component Stock** hoặc form linh kiện |
| 4 | Ai lấy, lúc nào? | Phiếu **Done** → tab **Pick History** hoặc **Component Usage** → **Picked By**, **Date** |
| 5 | Theo đúng MO? | Usage → filter **Production** / group **By MO** |
| 6 | BOM sản phẩm đã xuất? | Form SP → tab linh kiện, cột **Issued** = tick |

**Menu tra cứu:** **Components → Component Usage** — lọc **Production**, nhóm **By Picker** hoặc **By MO**.

### Checklist in trên giấy (tuỳ chọn)

Trước khi NV lên kho: **Print** phiếu Draft (PDF có cột ☐ checklist) → ký tay từng dòng → vào hệ thống tick **Checked** → **Confirm Issue**.

---

## 8. Cảnh báo tồn & bổ sung {#sec-8}

> **Phạm vi:** chỉ **sản phẩm Odoo** — linh kiện Smart không có Stock Alerts / Replenishment tự động ([§1b.8](#sec-1b-8)).

### 8.1. Cấu hình ngưỡng {#sec-8-1}

| | |
|--|--|
| **Menu** | **Products → Products** → form SP |

**Các bước:** Đặt **Min Qty**, **Max Qty**, tick **Critical** → **Save**.

### 8.2. Xem cảnh báo {#sec-8-2}

| | |
|--|--|
| **Menu** | **Products → Stock Alerts** hoặc KPI **Cảnh báo tồn** trên Overview |

### 8.3. Bổ sung tồn {#sec-8-3}

| | |
|--|--|
| **Menu** | **Operations → Replenishment** |

**Các bước:** Chọn SP cần mua → tạo quy tắt / đề xuất → hoặc tạo **Purchase Request** (mục 11).

---

## 9. Giao hàng, chuyển nội bộ, kiểm kê, hủy {#sec-9}

Dùng menu Odoo chuẩn gom dưới **Kho thông minh → Operations**:

| Tính năng | Menu | Các bước tóm tắt |
|-----------|------|------------------|
| **Giao hàng** | Deliveries | Tạo/mở phiếu OUT → kiểm tra dòng → Reserve → Validate |
| **Chuyển nội bộ** | Internal | New → kho nguồn/đích → Validate |
| **Kiểm kê** | Adjustments → Physical Inventory | Tạo kiểm kê → đếm → Apply |
| **Hủy / thanh lý** | Scrap | New → SP + số lượng → Validate |

**Quyền:** Stock User; một số thao tác cần Stock Manager.

---

## 10. Kho mặc định theo user {#sec-10}

| | |
|--|--|
| **Menu** | **Settings → Users → [User]** |
| **Trường** | **Default Warehouse (Smart Inventory)** |

**Các bước:** Chọn kho → **Save**.

**Kết quả:** SP/linh kiện mới và cảnh báo tồn gắn đúng kho của user.

---

# Phần B — Mua hàng {#part-b}

## 11. Đề xuất mua — vật tư {#sec-11}

| | |
|--|--|
| **Menu** | **Kho thông minh → Operations → Procurement → Purchase Requests** |
| **Loại** | **Materials / Spare Parts** |
| **Ai tạo** | Requester (mọi Internal User) |
| **Ai duyệt** | Dept Manager → Purchasing |

**Các bước — người tạo**

1. **New** → loại **Materials**.
2. Điền kho đích, NCC gợi ý, ngày cần, lý do.
3. Tab **Lines:** sản phẩm, số lượng, giá dự kiến.
4. **Submit**.

**Các bước — duyệt**

1. Trưởng BP: mở đề xuất **Submitted** → **Dept. Approve**.
2. Mua hàng: **Approve** (trạng thái **Approved**).
3. Mua hàng: **Create Purchase Order** → xử lý PO (mục [14](#sec-14)).

**Từ chối:** **Reject** ở bất kỳ bước duyệt (trước Done).

---

## 12. Đề xuất mua — thiết bị {#sec-12}

| | |
|--|--|
| **Loại** | **Equipment / Asset** |
| **Khác biệt** | Bắt buộc **Director Approve** trước khi Purchasing **Approve** |

**Các bước — duyệt**

1. **Submit** (người tạo).
2. **Dept. Approve**.
3. **Director Approve** (Giám đốc).
4. **Approve** (Purchasing) — *không duyệt được nếu chưa qua Giám đốc*.
5. **Create Purchase Order** → Confirm PO → nhập kho.
6. Sau validate IN: hệ thống tạo **Maintenance Equipment** → nút **Equipment** trên đề xuất.

**Kết quả:** Đề xuất **Done**; có bản ghi thiết bị trong Maintenance.

---

## 13. Đề xuất mua — dịch vụ {#sec-13}

| | |
|--|--|
| **Loại** | **Service** |

**Các bước:** Giống vật tư (Submit → Dept → Purchasing Approve). Nhận hàng có thể không qua kho — tùy dòng SP trên đề xuất.

---

## 14. Đơn mua & nhận hàng từ PO {#sec-14}

| | |
|--|--|
| **Menu PO** | **Procurement → Purchase Orders** |
| **Ai dùng** | Purchasing, Thủ kho |

**Các bước — mua hàng**

1. Từ đề xuất **Approved** → **Create Purchase Order** (hoặc tạo PO thủ công).
2. Bổ sung điều khoản, **Confirm** PO.

**Các bước — nhận SP**

**Cách 1 — Inbound (SP + linh kiện cùng lúc):** [mục 2](#sec-2).

**Cách 2 — Chỉ SP:** **Stock Receipts (Odoo)** → Validate [mục 3](#sec-3).

**Kết quả:** Tồn tăng; đề xuất có thể chuyển **Done** khi nhập xong (thiết bị: kèm tạo Equipment).

---

## 15. PO mua linh kiện (cột Component) {#sec-15}

| | |
|--|--|
| **Màn hình** | Form **Purchase Orders**, tab dòng đơn |

**Các bước**

1. Thêm dòng → chọn **Component** (vd. Water Sensor) → hệ thống gắn SP mua hàng phụ.
2. Số lượng, đơn giá → **Confirm** PO.
3. **Không** nhận linh kiện qua phiếu IN Odoo.
4. **Inbound Receipts → New** → chọn **Đơn mua** → tab **Components** (tự load) → **Confirm Receipt**.

**Kết quả:** Tồn `smart.component` tăng; stock SP mua hàng phụ **không** tăng tồn thực.

---

## 16. RFQ, Vendor, báo cáo mua {#sec-16}

| Menu | Công dụng | Quyền |
|------|-----------|--------|
| **Requests for Quotation** | Tạo/sửa RFQ, gửi NCC | Purchase User |
| **Purchase Orders** | Danh sách & form PO | Purchase User |
| **Vendors** | Danh mục NCC | Purchase User |
| **Reporting → Purchase Analysis** | Báo cáo mua | Purchase Manager |

**RFQ tóm tắt:** New → chọn NCC & dòng → **Send by Email** → **Confirm** chuyển PO khi chốt.

---

## 17. Import NVLSX {#sec-17}

| | |
|--|--|
| **Menu** | **Procurement → Import NVLSX** |
| **Quyền** | **Purchasing** |
| **Yêu cầu** | `openpyxl` trong container |

**Các bước**

1. Copy file Excel lên server (mặc định wizard: `/tmp/nvlsx.xlsx`).
2. Mở wizard → đường dẫn file → tick **Skip existing** nếu cần.
3. **Import**.

**Kết quả:** Tạo/cập nhật dữ liệu theo sheet (xem cấu trúc trong code `nvlsx_import.py`).

```bash
docker exec -u root odoo pip3 install openpyxl
```

---

# Phần C — Barcode, sản xuất, bảo trì {#part-c}

## 18. Quét mã vạch phiếu nhập {#sec-18}

| | |
|--|--|
| **Menu** | **Operations → Barcode Scan** hoặc nút trên form phiếu IN |
| **Điều kiện** | Phiếu IN trạng thái chưa Done/Cancel |

**Các bước**

1. Mở phiếu **Stock Receipts (Odoo)** (draft/assigned).
2. **Scan Barcode**.
3. Quét hoặc gõ mã → **Add** (tìm `barcode` / `default_code` của SP).
4. **Validate** phiếu.

**Không dùng cho:** linh kiện Smart → dùng Inbound/Component Receipt.

---

## 19. Workflow yêu cầu sản xuất {#sec-19}

> **Phạm vi:** luồng nghiệp vụ từ khi có **nhu cầu sản xuất** đến khi **lấy đủ vật tư linh kiện Smart** và **hoàn thành lệnh sản xuất (MO)** trên Odoo.  
> Module: `mrp`, `smart_inventory`, `smart_manufacturing` (v9.4+). Thao tác chi tiết từng bước lấy hàng: [§7b](#sec-7b).

### 19.1. Khái niệm & hai tầng BOM {#sec-19-1}

Hệ thống **không có** model riêng tên “Yêu cầu sản xuất”. Nghiệp vụ thực tế gồm **hai phần song song**:

| Tầng | Hệ thống | Mục đích | Trừ tồn qua |
|------|----------|----------|-------------|
| **Thành phẩm Odoo** | BOM MRP (`mrp.bom`) + **Lệnh sản xuất (MO)** | Ra lệnh SX, tiêu hao **nguyên liệu Odoo** (`product.product`) | MO Odoo (Reserve / Produce) |
| **Linh kiện Smart** | BOM trên form **Sản phẩm** (tab Components) + **Production Pick List** | Lấy **ốc, vít, board…** (`smart.component`) theo checklist | **Confirm Issue** trên Pick List |

**Quan trọng:** Linh kiện Smart **không** tự trừ khi Confirm MO — phải qua **Production Pick List**. Ngược lại, MO Odoo **không** trừ linh kiện Smart.

**Chứng từ trung tâm của “yêu cầu lấy vật tư SX”:** `smart.component.issue` loại **Production** (menu **Production Pick List**).

### 19.2. Vai trò nghiệp vụ {#sec-19-2}

| Vai trò | Việc chính | Menu / quyền |
|---------|------------|--------------|
| **Kế hoạch / Quản đốc SX** | Tạo MO; tạo Pick List; gán lịch; Load from MO | MRP User/Manager; Production Pick List |
| **Thợ / NV sản xuất** | Lên kho, đối chiếu vật tư, tick **Checked** | Đăng nhập user cá nhân; Stock User |
| **Thủ kho** | Hỗ trợ lấy hàng; Confirm; Reverse nếu sai | Stock User / Stock Manager |
| **Kế toán / QC** | Đối soát Usage, tồn, BOM Issued | Component Usage, Component Stock |

Nhóm Smart Manufacturing (Settings → Users):

| Nhóm | Quyền |
|------|--------|
| **Production Operator** | MRP User + menu SX Smart |
| **Production Manager** | MRP Manager + Operator |

### 19.3. Sơ đồ workflow end-to-end {#sec-19-3}

```mermaid
flowchart TB
    subgraph prep [Chuẩn bị]
        A1[BOM linh kiện Smart trên Sản phẩm]
        A2[BOM Odoo MRP nếu cần NVL SP]
        A3[Kiểm tồn linh kiện / mua bổ sung]
    end
    subgraph mo [Ra lệnh SX]
        B1[Tạo MO trên Odoo]
        B2[Confirm MO]
    end
    subgraph pick [Yêu cầu lấy vật tư]
        C1[Production Pick List — Draft]
        C2[Chọn MO → Load from MO]
        C3[Scheduled Date + điều chỉnh SL]
    end
    subgraph wh [Thực hiện tại kho]
        D1[NV tick Checked từng dòng]
        D2{Đủ một phần?}
        D3[Confirm Picked Lines → Partial]
        D4[Confirm All → Done]
    end
    subgraph finish [Kết thúc]
        E1[Component Usage + trừ tồn Smart]
        E2[Produce / Done MO Odoo]
        E3[Thành phẩm nhập kho SP]
    end
    prep --> mo --> pick --> wh
    D2 -->|Chưa hết| D3 --> D1
    D2 -->|Hết dòng| D4
    D3 --> D1
    D4 --> finish
```

### 19.4. Trạng thái Production Pick List {#sec-19-4}

| Trạng thái | Ý nghĩa nghiệp vụ | Thao tác tiếp |
|------------|-------------------|---------------|
| **Draft** | Đã lập danh sách vật tư; **chưa trừ tồn** | NV tick Checked → Confirm |
| **Partially Picked** | Một phần dòng đã Confirm; còn dòng chưa lấy | Tiếp tục tick → **Confirm Picked Lines** |
| **Done** | Mọi dòng đã trừ tồn | Đối soát Usage; hoàn thành MO |
| **Cancelled** | Hủy phiếu Draft/Partial chưa pick hết | Tạo Pick List mới nếu cần |

**Sau Done/Partial:** không xóa phiếu — dùng **Reverse** (Stock Manager + **Reversal Reason**) để hoàn tồn.

### 19.5. Giai đoạn 1 — Chuẩn bị {#sec-19-5}

**1. BOM linh kiện Smart** ([§6](#sec-6))

- Form **Sản phẩm** → tab **Components**: linh kiện + SL / 1 SP.
- Linh kiện theo **seri**: bật unit tracking; nhập mã trên BOM nếu cần.

**2. BOM Odoo (tuỳ chọn)** — **Manufacturing → Bills of Materials**: NVL dạng `product.product` cho MRP.

**3. Tồn kho**

- **Component Stock** / Overview: đủ linh kiện cho MO?
- Thiếu → **Purchase Request** ([§11](#sec-11)) → PO → **Inbound / Component Receipt** ([§2](#sec-2)).

**4. Kho mặc định user** ([§10](#sec-10)): NV lấy hàng và quản đốc cần gán warehouse.

### 19.6. Giai đoạn 2 — Ra lệnh sản xuất (MO) {#sec-19-6}

| | |
|--|--|
| **Menu** | **Kho thông minh → Operations → Manufacturing → Manufacturing Orders** |
| **Model** | `mrp.production` |

**Các bước**

1. **New** → chọn **Product**, **Quantity**, **BOM** (Odoo).
2. **Confirm** MO → trạng thái *Confirmed* / *In Progress*.
3. Ghi nhớ **mã MO** (vd. `WH/MO/00123`) — dùng cho Pick List.

**MO làm gì / không làm gì**

| MO Odoo | Pick List Smart |
|---------|-----------------|
| Tiêu hao NVL `product.product` theo BOM MRP | Trừ `smart.component` |
| Tạo thành phẩm vào kho SP khi Produce/Done | Ghi **ai lấy, lúc nào, bao nhiêu** linh kiện |
| Check availability NVL Odoo | Checklist vật tư Smart |

### 19.7. Giai đoạn 3 — Tạo yêu cầu lấy vật tư (Production Pick List) {#sec-19-7}

| | |
|--|--|
| **Menu** | **Operations → Transfers → Production Pick List** |
| **Model** | `smart.component.issue` (`issue_type = production`) |

#### Cách A — Từ MO (khuyến nghị, cần `smart_manufacturing`)

1. **Production Pick List → New**.
2. Chọn **Manufacturing Order** = MO vừa Confirm.
3. Bấm **Load from MO** (hoặc đổi MO → hệ thống tự load):
   - Điền **Production Order**, **Product**, **Warehouse**, **Origin**.
   - Tab **Components**: SL = `BOM linh kiện × qty MO`.
4. Chỉnh **Scheduled Date** (ca/lịch lấy vật tư).
5. Điều chỉnh SL / thêm/bớt dòng nếu thực tế khác BOM.
6. **Save** → **Draft**.

#### Cách B — Thủ công (không MO hoặc SX thử)

1. **New** → **Issue Type** = **Production**.
2. Gõ **Production Order** (mã lệnh nội bộ).
3. Thêm dòng **Components** tay hoặc từ **Sản phẩm → Create Component Issue** → đổi type **Production**.

#### Cách C — Từ BOM sản phẩm (không gắn MO)

**Products → Sản phẩm → Create Component Issue** → **Issue Type** = Production → điền **Production Order** + **Scheduled Date**.

**Thông báo trên MO:** khi Confirm Pick List, hệ thống **post note** lên chatter MO (`X/Y lines picked`).

### 19.8. Giai đoạn 4 — Lấy vật tư tại kho (checklist) {#sec-19-8}

Chi tiết từng thao tác: [§7b](#sec-7b).

**Tóm tắt nghiệp vụ**

| Bước | Ai | Hành động | Hệ thống ghi |
|------|-----|-----------|--------------|
| 1 | NV | Mở phiếu **Draft** | — |
| 2 | NV | Đối chiếu vật tư thực tế | — |
| 3 | NV | Tick **Checked** từng dòng | **Picked By**, **Picked At** |
| 4 | NV/Thủ kho | **Confirm Picked Lines** (một phần) | Trừ tồn dòng đã tick → **Partial** |
| 5 | NV/Thủ kho | Tick nốt → **Confirm All** | Trừ hết → **Done** |

**Quy tắc bắt buộc**

- **Confirm All:** mọi dòng phải **Checked** — nếu không → lỗi *"Check all material lines..."*.
- **Confirm Picked Lines:** ít nhất một dòng Checked chưa pick.
- Linh kiện **theo seri:** nhập **Unit Codes** (mỗi mã một dòng) **trước** khi tick.
- NV phải **đăng nhập tài khoản của mình** khi tick (audit đúng người lấy).

**Nhiều ca / lấy từng phần**

```
Draft → tick 3/10 dòng → Confirm Picked Lines → Partial
     → ca sau tick thêm → Confirm Picked Lines …
     → tick hết → Confirm All → Done
```

### 19.9. Giai đoạn 5 — Hoàn thành sản xuất {#sec-19-9}

1. **Đối soát** Pick List **Done** + **Component Usage** ([§19.10](#sec-19-10)).
2. Trên **MO Odoo**: **Check availability** NVL → **Produce** / hoàn thành Work Order.
3. **Mark Done** MO → thành phẩm SP vào kho; NVL Odoo tiêu hao theo BOM MRP.

**Thứ tự khuyến nghị:** lấy đủ linh kiện Smart (**Done** Pick List) **trước** hoặc **song song** Produce — tùy quy trình xưởng; hệ thống **không** liên kết tự động trạng thái MO ↔ Pick List.

### 19.10. Đối soát & báo cáo {#sec-19-10}

| # | Kiểm tra | Cách xem |
|---|----------|----------|
| 1 | Pick List **Done**? | Filter **Done** trên Production Pick List |
| 2 | Đủ dòng vật tư? | **Checklist** = `N/N`; tab Components |
| 3 | Tồn linh kiện giảm? | **Component Stock** |
| 4 | Ai lấy, lúc nào? | **Picked By / Picked At**; **Component Usage** |
| 5 | Đúng MO? | Usage filter **Production**; group **By MO** |
| 6 | BOM SP đã xuất? | Form SP → Components → cột **Issued** |
| 7 | MO có ghi nhận pick? | Chatter MO — note Smart components picked |

**Menu:** **Components → Component Usage** — lọc **Production**, nhóm **By Picker** / **By MO**.

### 19.11. Xử lý ngoại lệ {#sec-19-11}

| Tình huống | Xử lý |
|------------|--------|
| **Thiếu linh kiện** trước SX | Purchase Request → nhập kho → tiếp tục Pick List |
| **Confirm nhầm** / lấy sai SL | Stock Manager → **Reversal Reason** → **Reverse** → sửa Draft mới |
| **Hủy kế hoạch SX** (Draft/Partial) | **Cancel** Pick List; Cancel MO trên Odoo |
| **Chỉ lấy một phần** ca 1 | **Confirm Picked Lines** → **Partial**; ca sau tiếp tục |
| **Không có MO Odoo** | Gõ **Production Order** tay; load BOM từ sản phẩm |
| **Load from MO trống dòng** | SP chưa có BOM linh kiện Smart → cấu hình tab Components |
| **Cần in checklist giấy** | **Print** phiếu Draft (PDF) → ký tay → nhập Checked → Confirm |

### 19.12. Phân quyền liên quan {#sec-19-12}

| Hành động | Quyền tối thiểu |
|-----------|-----------------|
| Tạo / sửa Pick List Draft | Stock User |
| Tick Checked, Confirm | Stock User |
| Reverse Pick List Done/Partial | Stock Manager + lý do |
| Tạo / Confirm MO | MRP User |
| Load from MO, menu Manufacturing Smart | `smart_manufacturing` + MRP |

### 19.13. Checklist hoàn tất yêu cầu SX {#sec-19-13}

- [ ] MO **Confirmed** (hoặc có mã **Production Order** nội bộ)
- [ ] Pick List **Done** (hoặc **Partial** có kế hoạch ca tiếp)
- [ ] Mọi dòng vật tư **Checked** trước Confirm cuối
- [ ] **Component Usage** khớp MO + SL BOM
- [ ] Tồn linh kiện Smart đã giảm đúng
- [ ] MO Odoo **Done**; thành phẩm SP đã nhập kho (nếu áp dụng MRP)

**Use case tham chiếu:** UC-KHO-02 trong [inventory.md](./inventory.md).

---

## 20. Bảo trì & thiết bị {#sec-20}

| | |
|--|--|
| **Menu** | **Operations → Maintenance** |
| **Module** | `maintenance` |

| Tính năng | Các bước tóm tắt |
|-----------|------------------|
| **Thiết bị** | Maintenance → Equipment → New / xem từ đề xuất thiết bị |
| **Yêu cầu bảo trì** | Maintenance → Maintenance Requests → New → Gán thiết bị → Lên lịch → Done |
| **Dashboard** | Xem KPI bảo trì chuẩn Odoo |

Thiết bị từ đề xuất mua: tự sinh sau nhập kho (mục [12](#sec-12)).

---

# Phần D — Chấm công (Smart Attendance) {#part-d}

> **Phạm vi tài liệu:** mô tả nghiệp vụ **đang triển khai** trong module `smart_attendance` v2.2.1 trên Odoo Community, dùng **`hr.employee`** — **không** dùng app Attendances (`hr_attendance`) của Odoo.

---

## 21. Tổng quan nghiệp vụ {#sec-21}

### 21.1. Mục tiêu {#sec-21-1}

| Mục tiêu | Cách hệ thống đáp ứng |
|----------|------------------------|
| NV tự chấm công khi vào/ra ca | Nút **Check In / Check Out** trên thanh menu (systray) |
| Công ty quy định giờ làm, muộn/sớm | Cấu hình **Work rules & schedule** theo công ty |
| NV xin phép / báo muộn / về sớm | **Đơn nghỉ** (`smart.attendance.leave.request`) → Officer duyệt |
| HR điều chỉnh ca sai | Officer/Admin sửa **Check In/Out** trên form ca |
| Theo dõi giờ làm | Trường **Worked hours**, báo cáo **Overview / Reporting** |

### 21.2. Dữ liệu chính {#sec-21-2}

| Model | Mô tả nghiệp vụ |
|-------|-----------------|
| `smart.hr.attendance` | **Một ca làm** = một cặp Check In → Check Out |
| `smart.attendance.leave.request` | Đơn phép tháng / nghỉ / muộn / về sớm |
| `smart.attendance.config` | Quy tắc ca, tolerance, ngày lễ (theo **công ty**) |
| `smart.attendance.work.day` | Lịch làm việc từng thứ trong tuần |
| `smart.attendance.holiday` | Ngày lễ / nghỉ công ty |

### 21.3. Luồng nghiệp vụ tổng quát {#sec-21-3}

```mermaid
flowchart LR
    A[HR cấu hình ca & ngày lễ] --> B[NV gán user ↔ employee]
    B --> C[NV Check In systray]
    C --> D{Trong quy tắc?}
    D -->|Cảnh báo / chặn| E[Ghi chú trên ca]
    D -->|OK| F[Làm việc]
    F --> G[NV Check Out]
    G --> H[Tính Worked hours / Late / Early leave]
    I[NV nộp đơn nghỉ/muộn] --> J[Officer duyệt]
    J --> H
    K[HR sửa ca nếu sai] --> H
```

### 21.4. Điều kiện tiên quyết {#sec-21-4}

| Yêu cầu | Ghi chú |
|---------|---------|
| Module **`hr`** + **`smart_attendance`** đã cài | Không cài `hr_attendance` |
| Mỗi NV chấm công có **Related User** trên `hr.employee` | User đăng nhập = NV đó |
| **Timezone** trên employee (hoặc user) | Tính muộn/sớm theo giờ địa phương NV |
| Bật **Systray check in/out** (Settings) | Theo từng công ty |

---

## 22. Thiết lập ban đầu {#sec-22}

### 22.1. Gán nhân viên ↔ user {#sec-22-1}

| | |
|--|--|
| **Menu** | **Employees → Employees** |
| **Ai cấu hình** | HR Manager / Attendance Administrator |

**Các bước**

1. Mở hoặc tạo **nhân viên**.
2. Tab **HR Settings**: gán **Related User** (user Odoo NV dùng đăng nhập).
3. *(Khuyến nghị)* Điền **Timezone** (ví dụ `Asia/Ho_Chi_Minh`).
4. **Save**.

**Kết quả:** User thấy icon đồng hồ systray; mỗi lần Check In gắn đúng `hr.employee`.

**Lỗi thường gặp:** User không thấy nút chấm công → chưa gán Related User hoặc chưa bật systray (xem [§28](#sec-28)).

### 22.2. Gán Attendance Manager (Người quản lý chấm công) {#sec-22-2}

| | |
|--|--|
| **Trường trên employee** | **Attendance Manager** |
| **Ý nghĩa** | User **Officer** được phép xem/sửa ca của NV này |

**Cách gán**

- Trên form nhân viên: chọn user Officer làm **Attendance Manager**.
- Hoặc Officer mở hồ sơ NV → nút **Assign me** (chỉ gán chính mình).
- **Administrator** gán bất kỳ Officer nào.

**Nghiệp vụ:** Một Officer chỉ sửa được ca của NV có **Attendance Manager = chính user đó**, trừ **Administrator** (sửa mọi ca).

### 22.3. Cấp quyền Officer / Administrator {#sec-22-3}

**Settings → Users → tab Access Rights → Smart Attendance**

| Nhóm Odoo | Vai trò nghiệp vụ |
|-----------|-------------------|
| *(mặc định Internal User)* | Tự chấm systray; xem ca của mình; tạo đơn nghỉ |
| **Officer: Manage attendances** | Menu Smart Attendance; sửa ca NV được gán Attendance Manager; duyệt đơn |
| **Administrator** | Toàn quyền ca + đơn; cấu hình quy tắc; gán Attendance Manager tùy ý |

**Shortcut trên employee:** tick **Attendance administrator** → user liên kết được cấp nhóm Administrator.

---

## 23. Cấu hình ca làm & quy tắc {#sec-23}

### 23.1. Cài đặt nhanh {#sec-23-1}

| | |
|--|--|
| **Menu** | **Settings → Smart Attendance** (block app) |
| **Quyền** | Attendance **Administrator** |

| Tham số Settings | Ý nghĩa nghiệp vụ |
|------------------|-------------------|
| **Systray check in/out** | Bật/tắt nút chấm công trên thanh menu |
| **Standard hours / day** | Giờ công chuẩn/ngày (mặc định 8h) |
| **Rule enforcement** | `none` / `warn` / `strict` — xem [§23.3](#sec-23-3) |
| **Late tolerance** | Phút cho phép muộn sau giờ vào ca |
| **Block check-in on holidays** | Chặn/cảnh báo check-in ngày lễ |
| **Block check-in on rest days** | Chặn/cảnh báo check-in ngày nghỉ tuần |
| **Monthly paid leave** | Số ngày phép tháng/NV (quota đơn **Phép tháng**) |

Link **Open full configuration** → form đầy đủ.

### 23.2. Lịch tuần & ngày lễ {#sec-23-2}

| Menu | Nội dung |
|------|----------|
| **Smart Attendance → Configuration → Work rules & schedule** | Lịch **T2–CN**: ngày làm việc, giờ vào/ra, nghỉ trưa (phút) |
| **Smart Attendance → Configuration → Public holidays** | Ngày lễ cố định hoặc **Yearly recurring** (vd. 30/4–1/5 hàng năm) |

**Mặc định khi tạo config:** T2–T6 làm 08:00–17:00 (nghỉ trưa 60 phút); T7/CN nghỉ.

**Một công ty = một bản cấu hình** (`smart.attendance.config`).

### 23.3. Bảng tham số nghiệp vụ {#sec-23-3}

| Tham số | Mặc định | Tác dụng |
|---------|----------|----------|
| **Rule enforcement** | Warning only | `none`: không kiểm tra lịch; `warn`: cho chấm + ghi chú; `strict`: **chặn** check-in/out vi phạm |
| **Late tolerance (phút)** | 15 | Check-in sau `giờ vào ca + tolerance` → cờ **Late** |
| **Early leave tolerance (phút)** | 15 | Check-out trước `giờ tan ca − tolerance` → cờ **Early leave** |
| **Earliest check-in (phút trước giờ vào)** | 120 | Không cho check-in quá sớm (strict = lỗi) |
| **Latest check-out (phút sau giờ tan ca)** | 240 | Cửa sổ cho phép check-in muộn trong ngày |
| **Max hours / shift** | 16 | Cảnh báo màu ca quá dài |
| **Block rest day / holiday** | holiday=Yes | Kiểm soát check-in ngày nghỉ/lễ |

**Công thức tính cờ (sau khi duyệt đơn muộn/sớm nếu có):**

```
Muộn  = giờ check-in  > giờ vào ca + late_tolerance + phút được duyệt (đơn muộn)
Về sớm = giờ check-out < giờ tan ca − early_tolerance − phút được duyệt (đơn về sớm)
Giờ làm = check-out − check-in (giờ)
Giờ công kỳ vọng = (giờ tan − giờ vào) − nghỉ trưa (tối đa Standard hours/day)
```

**Ngày có đơn nghỉ/phép đã duyệt** (phép tháng, nghỉ có/không lương): **bỏ qua** kiểm tra muộn/sớm và chặn lịch khi check-in.

---

## 24. Check-in / Check-out hàng ngày {#sec-24}

### 24.1. Systray (cách NV dùng hàng ngày) {#sec-24-1}

| | |
|--|--|
| **Vị trí** | Icon đồng hồ góc phải thanh menu Odoo |
| **Ai dùng** | User đã link employee + systray bật |

**Quy trình**

1. **Check In** khi bắt đầu ca → tạo bản ghi `smart.hr.attendance` (chưa có Check Out).
2. Làm việc — systray hiển thị trạng thái **Checked in**, giờ hôm nay.
3. **Check Out** khi hết ca → điền Check Out, tính **Worked hours**.

**Ràng buộc hệ thống**

| Quy tắc | Mô tả |
|---------|--------|
| Một ca mở | Không Check In mới khi ca trước chưa Check Out |
| Không chồng ca | Không tạo ca mới nếu thời điểm nằm trong ca đã đóng |
| NV không sửa giờ trên form | Ca của **chính mình** chỉ sửa qua systray; muốn sửa giờ → nhờ HR |
| Không duplicate ca | Không copy bản ghi ca |

### 24.2. Chế độ ghi nhận & GPS {#sec-24-2}

Mỗi lần In/Out lưu **mode**: `systray` (từ nút menu), `kiosk`, hoặc `manual` (HR sửa tay).

| Dữ liệu kèm theo | Mô tả |
|------------------|--------|
| GPS (latitude/longitude) | Trình duyệt có thể hỏi quyền vị trí khi Check In/Out |
| IP, Browser | Ghi nhận tự động |
| Link bản đồ | Mở Google Maps nếu có tọa độ |

### 24.3. Cảnh báo vs chặn (enforcement) {#sec-24-3}

| Tình huống | `warn` | `strict` |
|------------|--------|----------|
| Check-in ngày lễ (block bật) | Ghi chú trên ca | **UserError — không chấm** |
| Check-in ngày nghỉ tuần (block bật) | Ghi chú | **Chặn** |
| Check-in quá sớm / quá muộn | Ghi chú | **Chặn** |
| Check-out về sớm | Ghi chú | **Chặn** |

Cảnh báo được **post** vào chatter của ca (mail note), ca vẫn được tạo nếu mode `warn`.

---

## 25. Đơn nghỉ / muộn / về sớm {#sec-25}

### 25.1. Loại đơn {#sec-25-1}

| Loại (EN) | Tiếng Việt | Phạm vi ngày | Tác dụng sau khi duyệt |
|-----------|------------|--------------|------------------------|
| **Monthly paid leave** | Phép tháng | Từ ngày → đến ngày | Trừ **quota phép tháng**; bỏ qua kiểm tra lịch ngày nghỉ |
| **Paid leave** | Nghỉ có lương | Từ → đến | Bỏ qua kiểm tra lịch các ngày trong khoảng |
| **Unpaid leave** | Nghỉ không lương | Từ → đến | Giống paid leave (chấm công) |
| **Late arrival** | Đi muộn | **Một ngày** | Cộng thêm phút tolerance muộn hoặc theo **giờ đến dự kiến** |
| **Early leave** | Về sớm | **Một ngày** | Cộng thêm phút tolerance về sớm hoặc theo **giờ về dự kiến** |

**Quota phép tháng:** đếm đơn **Submitted + Approved** trong cùng tháng; Submit/Approve bị chặn nếu vượt **Monthly paid leave (days)** trên config.

### 25.2. Quy trình nhân viên {#sec-25-2}

| | |
|--|--|
| **Menu** | **Employees → My leave requests** hoặc **Smart Attendance → My leave requests** |

1. **New** → chọn **Type**, **Từ ngày / Đến ngày**, **Lý do**.
2. Với **Late / Early**: nhập **số phút** hoặc **giờ dự kiến** (vd. `8.5` = 08:30).
3. **Submit** → trạng thái **Submitted**.
4. Chỉ sửa/xóa khi còn **Draft**; đơn của chính mình.

### 25.3. Quy trình duyệt (Officer trở lên) {#sec-25-3}

| | |
|--|--|
| **Menu** | **Smart Attendance → Leave requests** |

| Trạng thái | Hành động Officer |
|------------|-------------------|
| Submitted | **Approve** / **Refuse** |
| Approved / Refused | **Reset to Draft** (cho NV sửa lại) |

Officer chỉ thấy đơn của NV mình là **Attendance Manager** (trừ Administrator).

### 25.4. Trạng thái đơn {#sec-25-4}

```
Draft → Submit → Submitted → Approve → Approved
                          ↘ Refuse → Refused → Reset to Draft → Draft
```

---

## 26. HR sửa ca & báo cáo {#sec-26}

### 26.1. Sửa ca (Officer / Administrator) {#sec-26-1}

| | |
|--|--|
| **Menu** | **Smart Attendance → Overview** |
| **Menu cá nhân NV** | **Employees → My Attendances** (chỉ xem) |

**Ai sửa được giờ Check In/Out trên form?**

| User | Ca của mình | Ca NV khác |
|------|-------------|------------|
| NV thường | **Không** (dùng systray) | Không |
| Officer | Không | **Có** — nếu là Attendance Manager của NV đó |
| Administrator | Không | **Có** — mọi NV |

**Thao tác Officer:** mở ca → sửa **Check In / Check Out** → Save. Mode ghi **manual**.

**Không** tạo ca mới thủ công trên form (trừ HR có quyền sửa) — NV phải dùng systray.

### 26.2. Báo cáo {#sec-26-2}

| Menu | Mục đích |
|------|----------|
| **Overview** | Danh sách ca — lọc theo NV, phòng ban, muộn, về sớm |
| **Reporting** | Pivot/graph phân tích giờ làm |
| **My Attendances** | NV xem lịch sử ca của mình |

**Cột hữu ích trên ca:** Worked hours, Expected hours, Late, Early leave, Rest day, Public holiday, GPS.

---

## 27. Phân quyền & menu chấm công {#sec-27}

### 27.1. Bảng quyền {#sec-27-1}

| Nhóm | Menu chính | Nghiệp vụ |
|------|------------|-----------|
| **Internal User** | My Attendances, My leave requests, Systray | Tự chấm; xem ca mình; tạo đơn |
| **Officer** | + Overview, Reporting, Leave requests | Sửa ca NV được gán; duyệt đơn |
| **Administrator** | + Configuration (Work rules, Holidays) | Cấu hình toàn công ty; sửa mọi ca |

### 27.2. Sơ đồ menu {#sec-27-2}

```
Smart Attendance (Officer+)
├── Overview          → smart.hr.attendance
├── Reporting         → báo cáo ca
├── Leave requests    → duyệt đơn (Officer+)
└── Configuration (Admin)
    ├── Work rules & schedule
    └── Public holidays

Employees (HR)
├── My Attendances    → ca của tôi
└── My leave requests → đơn của tôi
```

---

## 28. Xử lý sự cố chấm công {#sec-28}

| Triệu chứng | Nguyên nhân | Cách xử lý |
|-------------|-------------|------------|
| Không thấy nút chấm công | Chưa gán Related User; systray tắt | Gán user trên employee; Settings → bật Systray |
| Systray báo *needs employee setup* | User chưa link employee | HR tạo/link `hr.employee` |
| Check In bị **chặn** | Rule **strict** + ngoài giờ/lễ/nghỉ | Đổi enforcement → `warn`; hoặc HR sửa lịch; NV nộp đơn nghỉ |
| Bị đánh dấu **Late** dù có phép | Chưa duyệt đơn muộn; duyệt sau khi chấm | NV nộp **Late arrival** → Officer **Approve**; HR sửa ca nếu cần |
| Không Check In được — ca cũ mở | Quên Check Out hôm trước | HR mở ca → điền Check Out; hoặc Officer sửa |
| Không sửa giờ trên form | Đúng nghiệp vụ — NV không sửa ca mình | Dùng systray; nhờ HR |
| Officer không thấy ca NV | Chưa gán **Attendance Manager** | Admin gán Officer trên employee |
| Hết phép tháng | Quota **Monthly paid leave** | Tăng quota config; hoặc dùng Paid/Unpaid leave |
| Muốn dùng app Attendances Odoo | Không tương thích | Chỉ dùng **Smart Attendance** |

**Script kiểm tra tự động:** `scripts/test_smart_attendance.py` (check-in, muộn, đơn nghỉ).

---

## Menu Vận hành — khi nào dùng gì? {#menu-van-hanh}

Menu **Kho thông minh → Vận hành** (Operations) gom các thao tác hàng ngày. Dưới đây là hướng dẫn **chọn đúng chức năng** theo tình huống thực tế.

> **Ghi nhớ nhanh:** Sản phẩm Odoo (`product.product`) và **linh kiện Smart** (`smart.component`) là **hai loại tồn khác nhau**. Quy ước đầy đủ: [§1b](#sec-1b). Linh kiện **không** nằm trong phiếu IN Odoo chuẩn — dùng **Phiếu nhập tổng hợp** hoặc **Component Receipts**.

### Sơ đồ chọn chức năng

```mermaid
flowchart TD
    A[Cần làm gì?] --> B{Nhập hay xuất?}
    B -->|Nhập hàng| C{SP Odoo + linh kiện Smart?}
    B -->|Xuất / chuyển| D{Loại hàng?}
    B -->|Mua| E[Procurement]
    B -->|Sản xuất| F[Manufacturing + Pick List]
    B -->|Sửa tồn| G[Adjustments]

    C -->|Cả hai| H[Phiếu nhập tổng hợp]
    C -->|Chỉ SP từ PO| I[Phiếu nhập stock Odoo]
    C -->|Chỉ linh kiện| J[Component Receipts / Inbound tab Components]

    D -->|Giao khách| K[Lệnh giao hàng]
    D -->|Chuyển kho nội bộ| L[Chuyển nội bộ]
    D -->|Lấy vật tư SX| M[Production Pick List]
    D -->|Xuất linh kiện khác| N[Component Issues]

    G -->|Đếm thực tế| O[Kiểm kê]
    G -->|Hỏng / hủy| P[Thanh lý]
```

---

### 1. Chuyển kho (Transfers) {#menu-1}

| Menu (VI) | Menu (EN) | Khi nào dùng | Không dùng khi | Ai dùng | Chi tiết |
|-----------|-----------|--------------|----------------|---------|----------|
| **Phiếu nhập tổng hợp** | Inbound Receipts | Nhận **một lần** cả sản phẩm Odoo (thép BOM, phụ kiện lưu kho) **và** linh kiện Smart; nhập từ PO có dòng linh kiện; cần in **một PDF** gom SP + linh kiện | Chỉ có SP thuần Odoo từ PO, không có linh kiện Smart | Thủ kho | [§2](#sec-2) |
| **Production Pick List** | Production Pick List | **Đặt lịch SX**, liệt kê vật tư theo MO; NV lên kho tick checklist → trừ tồn linh kiện; ghi **ai lấy, lúc nào, bao nhiêu** | Xuất linh kiện lắp thử / nội bộ / hỏng (dùng Component Issues) | Quản đốc tạo phiếu; NV lấy hàng Confirm | [§7b](#sec-7b) |
| **Component Issues** | Component Issues | Xuất linh kiện loại **Assembly** (lắp SP), **Internal**, **Scrap** — không gắn lịch SX/MO | Xuất vật tư cho ca sản xuất theo MO → dùng **Production Pick List** | Thủ kho / SX | [§7](#sec-7) |
| **Lệnh giao hàng** | Deliveries | Xuất **sản phẩm Odoo** giao khách (từ SO hoặc tạo tay); hàng đi ra ngoài công ty | Xuất linh kiện Smart (không phải product Odoo) | Thủ kho | [§9](#sec-9) |
| **Chuyển nội bộ** | Internal | Di chuyển **sản phẩm Odoo** giữa kho / vị trí trong công ty | Chuyển linh kiện Smart (chưa hỗ trợ qua phiếu nội bộ Odoo) | Thủ kho | [§9](#sec-9) |
| **Phiếu nhập stock (Odoo)** | Stock Receipts (Odoo) | Nhận **chỉ sản phẩm Odoo** từ PO; quét mã vạch SP trên phiếu IN; workflow Odoo chuẩn | Có linh kiện Smart cần nhập cùng lúc → dùng **Phiếu nhập tổng hợp** | Thủ kho | [§3](#sec-3) |

#### Ví dụ thực tế — Chuyển kho

| Tình huống | Chọn |
|------------|------|
| PO về thép `BOM-xxx` + sensor Smart, nhập một phiếu | **Phiếu nhập tổng hợp** → tab Products + Components → Confirm |
| PO chỉ có vật tư tiêu hao Odoo, không linh kiện Smart | **Phiếu nhập stock (Odoo)** → Validate |
| Sáng mai ca A lấy ốc + vít cho MO/001 | **Production Pick List** → tick Checked → **Confirm Picked Lines** |
| Thợ lắp thử 1 bộ linh kiện cho SP mẫu (không MO) | **Component Issues** → loại Assembly |
| Giao 10 thùng thành phẩm cho khách | **Lệnh giao hàng** |
| Chuyển hàng từ kho A sang kho B | **Chuyển nội bộ** |

---

### 2. Linh kiện (Components) — cùng tab Vận hành {#menu-2}

| Menu (VI) | Khi nào dùng | Không dùng khi | Chi tiết |
|-----------|--------------|----------------|----------|
| **Production Pick List** | *(trùng mục Chuyển kho)* Lấy vật tư SX | — | [§7b](#sec-7b) |
| **Component Issues** | *(trùng mục Chuyển kho)* Xuất linh kiện không theo lịch SX | — | [§7](#sec-7) |
| **Component Receipts** | Chỉ nhập **linh kiện lẻ**, không có sản phẩm Odoo; nhập nhanh 1 loại linh kiện | Nhập kèm SP Odoo → dùng **Phiếu nhập tổng hợp** | [§4](#sec-4) |
| **Component Stock** | Xem tồn linh kiện: hiện có, incoming, outgoing | Thao tác nhập/xuất (dùng phiếu tương ứng) | [§1b](#sec-1b), [§5.3](#sec-5-3) |
| **Component Usage** | Tra cứu **ai lấy vật tư, lúc nào, bao nhiêu**; đối soát sau Confirm | Nhập/xuất mới | [§7b](#sec-7b) |
| **Component Units** | Quản lý **mã seri** từng chi tiết (sensor, board…) | Linh kiện tồn theo số lượng bulk | [§5](#sec-5) |
| **Component Categories** | Phân loại linh kiện (điện, ống nước, vật tư chung…) | — | [§5](#sec-5) |

---

### 3. Điều chỉnh (Adjustments) {#menu-3}

| Menu (VI) | Menu (EN) | Khi nào dùng | Không dùng khi | Ai dùng |
|-----------|-----------|--------------|----------------|---------|
| **Kiểm kê** | Physical Inventory | Cuối kỳ / định kỳ **đếm thực tế** sản phẩm Odoo; số lệch so với hệ thống | Sửa sai do nhập/xuất nhầm phiếu → ưu tiên **Reverse** phiếu Smart hoặc phiếu đúng loại | Thủ kho / Kế toán |
| **Thanh lý** | Scrap | Hàng **hỏng, mất, hết hạn** — loại khỏi tồn sản phẩm Odoo | Linh kiện Smart hỏng → **Component Issues** loại Scrap | Thủ kho |

**Lưu ý:** Linh kiện Smart không qua menu Thanh lý Odoo. Xuất hỏng linh kiện: **Component Issues** → Issue Type = **Scrap / Damaged**.

---

### 4. Mua hàng (Procurement) {#menu-4}

| Menu (VI) | Menu (EN) | Khi nào dùng | Không dùng khi | Ai dùng | Chi tiết |
|-----------|-----------|--------------|----------------|---------|----------|
| **Bổ sung tồn** | Replenishment | Hệ thống gợi ý **mua lại** SP dưới Min Qty; xem rule reordering | Mua linh kiện Smart (chưa có auto reorder linh kiện) | Kế hoạch / Mua hàng | [§8](#sec-8) |
| **Đề xuất mua hàng** | Purchase Requests | NV/BP **đề xuất** mua vật tư, thiết bị, dịch vụ → workflow duyệt → tạo PO | Mua gấp không qua duyệt → tạo PO trực tiếp | Requester → Duyệt → Purchasing | [§11–13](#sec-11) |
| **Yêu cầu báo giá** | RFQ | Hỏi giá NCC trước khi chốt PO; so sánh nhiều NCC | Đã biết NCC và giá → tạo **Đơn mua hàng** luôn | Mua hàng | [§16](#sec-16) |
| **Đơn mua hàng** | Purchase Orders | **Chốt mua** với NCC; Confirm PO → sinh phiếu nhập | Chưa duyệt đề xuất nội bộ (nếu công ty bắt buộc workflow) | Mua hàng | [§14](#sec-14) |
| **Nhà cung cấp** | Vendors | Quản lý danh bạ NCC, điều khoản, liên hệ | — | Mua hàng | [§16](#sec-16) |

#### Luồng mua hàng khuyến nghị

```
Thiếu hàng → Đề xuất mua (Materials/Equipment/Service)
    → Duyệt BP → [Giám đốc nếu thiết bị] → Purchasing duyệt
    → Create PO → Confirm PO
    → Nhập: Phiếu nhập tổng hợp (SP + linh kiện) hoặc Stock Receipts (chỉ SP)
```

| Loại mua | Sau PO — nhập ở đâu |
|----------|---------------------|
| Sản phẩm Odoo thường | **Stock Receipts** hoặc Inbound tab Products |
| Dòng PO có cột **Component** (linh kiện Smart) | **Phiếu nhập tổng hợp** tab **Components** ([§15](#sec-15)) |
| Thiết bị | Nhập kho → tự tạo **Equipment** (Maintenance) |

---

### 5. Sản xuất (Manufacturing) {#menu-5}

*Cần cài module `mrp` + `smart_manufacturing`. Linh kiện Smart **không** tự trừ qua MO Odoo — dùng **Production Pick List** song song.*

| Menu (VI) | Menu (EN) | Khi nào dùng | Liên kết Smart | Chi tiết |
|-----------|-----------|--------------|----------------|----------|
| **Lệnh sản xuất** | Manufacturing Orders | Ra lệnh SX thành phẩm Odoo; theo dõi trạng thái MO; **chọn MO** trên Pick List | Pick List → chọn **Manufacturing Order** → Load from MO | [§19](#sec-19) |
| **Định mức (BOM)** | Bills of Materials | Định nghĩa **nguyên liệu Odoo** cần cho 1 SP (Odoo MRP) | BOM linh kiện Smart = tab **Components** trên form **Sản phẩm** ([§6](#sec-6)) | [§19](#sec-19) |
| **Lệnh tháo dỡ** | Unbuild Orders | Tháo thành phẩm → trả nguyên liệu Odoo về kho | Không ảnh hưởng linh kiện Smart | [§19](#sec-19) |
| **Work Orders** | Work Orders | Ca/chặng SX chi tiết (routing) — nếu bật routing | — | Odoo chuẩn |

#### Luồng sản xuất Smart (linh kiện)

```
1. Cấu hình BOM linh kiện trên Sản phẩm (tab Components)
2. Tạo Lệnh sản xuất (MO) trên Odoo
3. Production Pick List → chọn MO → Load from MO → đặt lịch
4. NV lấy vật tư → tick Checked → Confirm Picked Lines / Confirm All
5. Đối soát Component Usage
6. Hoàn thành MO trên Odoo (thành phẩm SP)
```

---

### 6. Bảo trì (Maintenance) {#menu-6}

*Cần module `maintenance`. Thiết bị thường vào hệ thống qua **Đề xuất mua Equipment**.*

| Menu (VI) | Menu (EN) | Khi nào dùng | Ai dùng | Chi tiết |
|-----------|-----------|--------------|---------|----------|
| **Bảng điều khiển** | Dashboard | Tổng quan yêu cầu BT, thiết bị cần xử lý | Quản lý BT | [§20](#sec-20) |
| **Yêu cầu bảo trì** | Maintenance Requests | Máy hỏng, báo sửa, giao việc kỹ thuật | NV / Kỹ thuật | [§20](#sec-20) |
| **Lịch bảo trì** | Maintenance Calendar | BT **định kỳ** (calendar view) | Quản lý BT | [§20](#sec-20) |
| **Thiết bị** | Equipment | Danh sách tài sản; mã tài sản từ đề xuất Equipment | Kế toán / BT | [§12](#sec-12) |

---

### 7. Quét mã (bổ sung) {#menu-7}

| Tình huống | Dùng |
|------------|------|
| Quét **sản phẩm Odoo** trên phiếu IN | **Scan Barcode** trên **Phiếu nhập stock (Odoo)** |
| Quét **mã linh kiện / seri Smart** khi nhập | **Scan Component** trên **Phiếu nhập tổng hợp** hoặc **Component Receipts** |
| Quét linh kiện trên phiếu IN Odoo | **Không được** — hệ thống báo lỗi, dùng Inbound/Component Receipt |

Chi tiết: [§18](#sec-18).

---

### 8. Hoàn tác & sửa sai {#menu-8}

| Tình huống | Cách xử lý |
|------------|------------|
| Confirm nhầm **Phiếu nhập tổng hợp** / **Component Issue** | **Stock Manager** → điền **Reversal Reason** → **Reverse** |
| Confirm nhầm **Phiếu nhập stock Odoo** | Return trên phiếu IN Odoo hoặc Reverse Inbound (nếu qua tổng hợp) |
| Lệch tồn không rõ nguồn | **Kiểm kê** (Physical Inventory) |
| Linh kiện hỏng | **Component Issues** → Scrap (không dùng Thanh lý Odoo) |

---

## Bảng tra nhanh: chọn tính năng nào? {#bang-tra-nhanh}

| Nhu cầu | Dùng |
|---------|------|
| **Hiểu tồn kho / On Hand / Available / Incoming / Outgoing** | [§1b Quy ước tồn kho](#sec-1b) |
| **Không biết chọn menu nào** | Đọc [Menu Vận hành — khi nào dùng gì?](#menu-van-hanh) |
| Nhập SP + linh kiện một phiếu | **Inbound Receipts** / Phiếu nhập tổng hợp |
| Chỉ nhập SP từ PO | **Stock Receipts** hoặc Inbound tab Products |
| Chỉ nhập linh kiện | **Component Receipts** hoặc Inbound tab Components |
| Xuất linh kiện lắp máy (không MO) | **Component Issues** → Assembly |
| Đặt lịch SX, NV lấy vật tư, checklist | **Production Pick List** → [§7b](#sec-7b) |
| Gắn MO + load BOM linh kiện | Pick List → **Manufacturing Order** → **Load from MO** |
| Lấy từng phần (nhiều ca) | **Confirm Picked Lines** → trạng thái Partial |
| Xem ai lấy vật tư, lúc nào | **Component Usage** |
| Giao hàng cho khách | **Deliveries** |
| Chuyển kho nội bộ SP | **Internal** |
| Đếm kho / lệch tồn | **Physical Inventory** |
| SP hỏng thanh lý | **Scrap** |
| Linh kiện hỏng | **Component Issues** → Scrap |
| Đề xuất mua nội bộ | **Purchase Requests** |
| Hỏi giá NCC | **RFQ** |
| Chốt mua | **Purchase Orders** |
| Tạo / theo dõi MO Odoo | **Manufacturing Orders** |
| BOM nguyên liệu Odoo | **Bills of Materials** (MRP) |
| BOM linh kiện Smart | **Products** → tab Components |
| Báo máy hỏng | **Maintenance Requests** |
| Quét SP Odoo | **Scan Barcode** trên phiếu IN |
| Quét linh kiện Smart | **Scan Component** trên Inbound / Component Receipt |
| Hoàn tác phiếu Smart | **Reverse** (Stock Manager + Reversal Reason) |
| Chấm công | Systray + **Smart Attendance** |

---

# Phụ lục

## Phụ lục A — Phân quyền {#phu-luc-a}

**Settings → Users → chọn user → tab Access Rights (Quyền truy cập)**

Cuộn xuống khối **Đề xuất mua hàng (Smart)** — bật/tắt từng vai trò bằng toggle (không phụ thuộc Purchase/Inventory Odoo chuẩn):

| Toggle trên user | Nút trên phiếu đề xuất | Ghi chú |
|------------------|------------------------|---------|
| **Duyệt bộ phận** | **Duyệt bộ phận** (Đã gửi) | Bước 1 mọi loại đề xuất |
| **Duyệt thiết bị (BGĐ)** | **Duyệt BGĐ** | Chỉ **thiết bị/tài sản**, sau bước BP |
| **Duyệt mua hàng & tạo PO** | **Duyệt mua hàng**, **Tạo PO** | Bước cuối; độc lập trưởng BP |
| **Thủ kho Smart** | Phiếu nhập, lấy vật tư SX… | Không liên quan duyệt mua |

Mọi **Internal User** mặc định là **Người đề xuất** (tạo & gửi) — không cần bật thêm.

**Quyền Odoo chuẩn (Purchase Administrator, Inventory Administrator…):**

| Quyền Odoo | Duyệt Smart Request? | Kho Smart? |
|------------|----------------------|------------|
| Purchase → Administrator | **Không tự động** — bật toggle Smart | Không |
| Purchase → User | Không (trừ khi bật toggle Phòng mua) | Không |
| Inventory → Administrator | Không | **Không tự động** — bật **Thủ kho Smart** |

**Workflow nút duyệt (ví dụ thiết bị, trạng thái Đã gửi):**

```
Đã gửi → [Duyệt bộ phận] → BP đã duyệt → [Duyệt BGĐ] → BGĐ đã duyệt → [Duyệt mua hàng] → Tạo PO
```

Vật tư/dịch vụ bỏ qua bước **Duyệt BGĐ**.

Sau khi đổi quyền: **đăng xuất → đăng nhập lại**.

**Smart Attendance:** xem chi tiết [Phần D — Chấm công](#part-d). Tóm tắt quyền:

| Nhóm (Settings → Users) | Nghiệp vụ |
|-------------------------|-----------|
| *(Internal User — mặc định)* | Systray Check In/Out; xem ca mình; tạo đơn nghỉ |
| **Officer: Manage attendances** | Sửa ca NV được gán Attendance Manager; duyệt đơn |
| **Administrator** | Cấu hình ca/lễ; sửa mọi ca; gán Attendance Manager |

Cần `hr` + `smart_attendance`; **không** cài `hr_attendance`. Mỗi NV có **Related User** trên `hr.employee`.

---

## Phụ lục B — Model & menu tham khảo {#phu-luc-b}

### Kho thông minh — menu chính

| Menu | Model / mô tả |
|------|----------------|
| **Inbound Receipts** | `smart.inbound.receipt` — phiếu nhập tổng hợp SP + linh kiện |
| **Production Pick List** | `smart.component.issue` (type Production) — lấy vật tư SX + checklist |
| **Component Issues** | `smart.component.issue` — xuất linh kiện |
| **Component Usage** | `smart.component.usage` — lịch sử: vật tư, SL, Picked By, thời gian |
| **Component Stock** | `smart.component` — tồn linh kiện |
| **Component Units** | `smart.component.unit` — mã seri từng chi tiết |

### Model quan trọng

| Model | Vai trò |
|-------|---------|
| `smart.inbound.receipt` | Phiếu nhập tổng hợp `INB/YYYY/xxxxx` |
| `smart.component.receipt` | Nhập linh kiện `CPR/…` |
| `smart.component.issue` | Phiếu xuất / lấy vật tư |
| `smart.component.issue.line` | Dòng vật tư + `is_checked`, `picked_by_id`, `picked_at` |
| `smart.component.usage` | Tiêu hao — ghi người lấy, thời gian, MO |
| `smart.product.component.line` | BOM linh kiện trên sản phẩm |
| `smart.purchase.request` | Đề xuất mua / thiết bị |

### Chấm công — menu & model

| Menu (VI) | Model | Ghi chú |
|-----------|-------|---------|
| **Overview** | `smart.hr.attendance` | Danh sách ca — HR/Officer |
| **My Attendances** | `smart.hr.attendance` | Ca của user hiện tại |
| **Leave requests** | `smart.attendance.leave.request` | Duyệt đơn — Officer+ |
| **My leave requests** | `smart.attendance.leave.request` | Đơn của NV |
| **Work rules & schedule** | `smart.attendance.config` | Quy tắc theo công ty |
| **Public holidays** | `smart.attendance.holiday` | Ngày lễ |

| Model | Vai trò |
|-------|---------|
| `smart.hr.attendance` | Ca làm: Check In/Out, Worked hours, Late, GPS |
| `smart.attendance.leave.request` | Đơn phép / muộn / về sớm |
| `smart.attendance.config` | Tolerance, enforcement, quota phép tháng |
| `smart.attendance.work.day` | Lịch T2–CN |
| `smart.attendance.holiday` | Ngày lễ công ty |

Trường mở rộng **`hr.employee`:** `attendance_manager_id`, `attendance_state`, `hours_today`.

### Trường tồn — linh kiện Smart (`smart.component`)

| Trường | Ý nghĩa |
|--------|---------|
| `qty_on_hand_stock` | On Hand — tồn thực (computed) |
| `qty_available` | Available = On Hand − Outgoing |
| `qty_incoming` | Incoming — phiếu nhập Draft |
| `qty_outgoing` | Outgoing — BOM chưa Issued + Issue Draft |
| `qty_on_hand` | Tồn bulk (stored; không dùng khi track seri) |
| `use_unit_tracking` | Bật = theo mã seri; tắt = bulk |
| `standard_price` / `inventory_value` | Giá vốn / giá trị tồn |
| `warehouse_id` | Kho gắn master linh kiện |

Chi tiết quy ước: [§1b](#sec-1b).

### Trường mở rộng trên sản phẩm

| Trường | Ý nghĩa |
|--------|---------|
| `smart_min_qty` / `smart_max_qty` | Ngưỡng tồn |
| `smart_is_critical` | Hàng quan trọng |
| `smart_warehouse_id` | Kho tính tồn |
| `smart_component_line_ids` | BOM linh kiện |

---

## Phụ lục C — Luồng nghiệp vụ tổng hợp {#phu-luc-c}

### Nhập kho từ mua hàng

```
Đề xuất mua → Duyệt → PO → Inbound Receipt (Products + Components) → Confirm Receipt
    → stock.picking (done) + smart.component.receipt (done)
```

### Lấy vật tư sản xuất (UC-KHO-02)

```
Chuẩn bị BOM → MO (Confirm) → Production Pick List (Load from MO)
→ tick Checked → Confirm Picked Lines / Confirm All
→ Component Usage → tồn linh kiện ↓ → Done MO
```

Chi tiết: [§19](#sec-19) (workflow) · [§7b](#sec-7b) (thao tác Pick List).

### Chấm công hàng ngày

```
HR cấu hình ca/lễ → NV Check In (systray) → [cảnh báo/chặn theo rule]
→ Check Out → Tính giờ / Late / Early leave
     ↓ (tuỳ chọn)
NV nộp đơn nghỉ/muộn/sớm → Officer Approve → ảnh hưởng tolerance ngày đó
     ↓ (nếu sai)
Officer/Admin sửa Check In/Out trên Overview
```

Chi tiết: [Phần D](#part-d).

### Thiết bị từ đề xuất

```
Đề xuất Equipment → Duyệt (kể cả Giám đốc) → PO → Nhập kho → Tạo Equipment trong Maintenance
```

---

## Phụ lục D — Xử lý sự cố thường gặp {#phu-luc-d}

| Triệu chứng | Nguyên nhân | Cách xử lý |
|-------------|-------------|------------|
| `Tác vụ "536" không tồn tại` | Bookmark URL action cũ | Hard refresh; mở `/odoo/smart-inventory` |
| `load_menus` lỗi 400 | Menu trỏ action đã xóa | Upgrade `smart_inventory` |
| Không thấy **Inbound Receipts** | Sai DB (`odoo` thay vì `odoo_tutorial`) | Đăng nhập **`odoo_tutorial`**; restart Odoo |
| Không thấy **Production Pick List** | Chưa upgrade `smart_inventory` | `-u smart_inventory` + Ctrl+Shift+R |
| Confirm Issue báo chưa tick checklist | Còn dòng chưa **Checked** | Tick hết tab Components |
| Cần hoàn tác phiếu đã Confirm | Không reset draft | **Stock Manager** → điền **Reversal Reason** → **Reverse** |
| Cần gắn MO Odoo | Chưa chọn MO | **Production Pick List** → chọn **Manufacturing Order** → **Load from MO** |
| Quét linh kiện Smart | Barcode cũ chỉ SP Odoo | **Scan Component** trên Inbound / Component Receipt |
| **Picked By** trống trên Usage cũ | Phiếu trước bản 9.3.4 | Bản mới ghi user khi tick Checked |
| Import NVLSX lỗi | Thiếu `openpyxl` | `docker exec -u root odoo pip3 install openpyxl` |
| Giao diện lúc Anh lúc Việt | Chưa upgrade / chưa chọn `vi_VN` | [mục 0.3](#sec-0-3) |
| Linh kiện không có trên phiếu IN | Đúng thiết kế | Dùng tab **Components** trên **Inbound Receipts** |
| Không thấy nút chấm công | Chưa link employee / systray tắt | [§22.1](#sec-22-1), Settings → Systray |
| Check In bị chặn | Rule **strict** + ngoài giờ/lễ | [§28](#sec-28) |
| NV không sửa được giờ ca | Đúng nghiệp vụ | Dùng systray; HR sửa trên Overview |
| Officer không duyệt/sửa được | Chưa gán Attendance Manager | [§22.2](#sec-22-2) |

---

## Phụ lục E — Cấu trúc thư mục addon {#phu-luc-e}

```
addons/
├── smart_inventory/       # Kho, linh kiện, phiếu nhập/xuất, overview
├── smart_procurement/     # Menu PO + security
├── smart_purchase_request/  # Đề xuất mua + NVLSX
├── smart_manufacturing/   # Menu MRP + Maintenance
├── smart_barcode/         # Quét mã trên stock.picking
└── smart_attendance/      # Chấm công + đơn nghỉ
```

---

## Phụ lục F — Phiên bản module {#phu-luc-f}

| Module | Version |
|--------|---------|
| smart_inventory | 18.0.9.4.0 (manifest `9.4.0`) |
| smart_barcode | 18.0.1.0.2 (manifest `1.0.2`) |
| smart_manufacturing | 18.0.1.0.1 (manifest `1.0.1`) |
| smart_procurement | 18.0.1.0.1 |
| smart_purchase_request | 18.0.1.2.0 |
| smart_attendance | 18.0.2.2.1 (manifest `2.2.1`) |

---

*Cập nhật theo addon trong `addons/smart_*`. UC nghiệp vụ: [inventory.md](./inventory.md).*
