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
- [0.1 Tổng quan](#01-tổng-quan)
- [0.2 Cài đặt & vận hành](#02-cài-đặt--vận-hành)
- [0.3 Ngôn ngữ tiếng Việt](#03-ngôn-ngữ-tiếng-việt)

### Kho thông minh
1. [Tổng quan kho (Overview)](#1-tổng-quan-kho-overview)
2. [Phiếu nhập tổng hợp](#2-phiếu-nhập-tổng-hợp-inbound-receipts)
3. [Phiếu nhập stock Odoo](#3-phiếu-nhập-stock-odoo)
4. [Nhập linh kiện lẻ](#4-nhập-linh-kiện-lẻ-component-receipts)
5. [Danh mục & master linh kiện](#5-danh-mục--master-linh-kiện)
6. [BOM linh kiện trên sản phẩm](#6-bom-linh-kiện-trên-sản-phẩm)
7. [Xuất linh kiện (Component Issue)](#7-xuất-linh-kiện-component-issue)
7b. [Lịch sản xuất — lấy vật tư & checklist](#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02)
8. [Cảnh báo tồn & bổ sung](#8-cảnh báo-tồn--bổ-sung)
9. [Giao hàng, chuyển nội bộ, kiểm kê, hủy](#9-giao-hàng-chuyển-nội-bộ-kiểm-kê-hủy)
10. [Kho mặc định theo user](#10-kho-mặc-định-theo-user)

### Mua hàng
11. [Đề xuất mua — vật tư](#11-đề-xuất-mua--vật-tư)
12. [Đề xuất mua — thiết bị](#12-đề-xuất-mua--thiết-bị)
13. [Đề xuất mua — dịch vụ](#13-đề-xuất-mua--dịch-vụ)
14. [Đơn mua & nhận hàng từ PO](#14-đơn-mua--nhận-hàng-từ-po)
15. [PO mua linh kiện (cột Component)](#15-po-mua-linh-kiện-cột-component)
16. [RFQ, Vendor, báo cáo mua](#16-rfq-vendor-báo-cáo-mua)
17. [Import NVLSX](#17-import-nvlsx)

### Khác
18. [Quét mã vạch phiếu nhập](#18-quét-mã-vạch-phiếu-nhập)
19. [Sản xuất (MRP)](#19-sản-xuất-mrp)
20. [Bảo trì & thiết bị](#20-bảo-trì--thiết-bị)

### Chấm công
21. [Thiết lập nhân viên chấm công](#21-thiết-lập-nhân-vên-chấm-công)
22. [Cấu hình ca làm & quy tắc](#22-cấu-hình-ca-làm--quy-tắc)
23. [Check-in / Check-out (systray)](#23-check-in--check-out-systray)
24. [Sửa ca & báo cáo (HR/Officer)](#24-sửa-ca--báo-cáo-hrofficer)
25. [Đơn nghỉ / muộn / về sớm](#25-đơn-nghỉ--muộn--về-sớm)

### Tra cứu nhanh
- [Menu Vận hành — khi nào dùng gì?](#menu-vận-hành--khi-nào-dùng-gì)
- [Bảng tra nhanh (1 dòng)](#bảng-tra-nhanh-chọn-tính-năng-nào)

### Phụ lục
- [A. Phân quyền](#phụ-lục-a-phân-quyền)
- [B. Model & menu tham khảo](#phụ-lục-b-model--menu-tham-khảo)
- [C. Luồng nghiệp vụ tổng hợp](#phụ-lục-c-luồng-nghiệp-vụ-tổng-hợp)
- [D. Xử lý sự cố](#phụ-lục-d-xử-lý-sự-cố-thường-gặp)
- [E. Cấu trúc addon](#phụ-lục-e-cấu-trúc-thư-mục-addon)
- [F. Phiên bản module](#phụ-lục-f-phiên-bản-module)

---

# Phần 0 — Cài đặt & hệ thống

## 0.1 Tổng quan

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

**Điều kiện trước khi thao tác:** Cài đủ module Odoo + addon `smart_*`; gán **kho mặc định** cho từng user ([mục 10](#10-kho-mặc-định-theo-user)); phân quyền theo [Phụ lục A](#phụ-lục-a-phân-quyền).

---

## 0.2 Cài đặt & vận hành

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

## 0.3 Ngôn ngữ tiếng Việt

1. **Settings → Languages** → cài / kích hoạt **Vietnamese**
2. User: **Preferences → Language** → **Tiếng Việt**
3. Upgrade module để nạp `i18n/vi_VN.po`:

```bash
docker exec odoo odoo -u smart_inventory,smart_barcode,smart_purchase_request,smart_procurement,smart_manufacturing,smart_hr,smart_attendance -d odoo_tutorial --stop-after-init
docker restart odoo
```

4. **Ctrl+Shift+R** trên trình duyệt

---

# Phần A — Kho thông minh

## 1. Tổng quan kho (Overview)

| | |
|--|--|
| **Menu** | **Kho thông minh** → mở app (màn đầu) hoặc `/odoo/smart-inventory` |
| **Ai dùng** | Thủ kho, quản lý kho |
| **Quyền** | Stock User trở lên |

**Các bước**

1. Mở app **Kho thông minh**.
2. Xem **KPI** (Cần nhận, Cần giao, Đang chờ, Trễ hạn, Cảnh báo tồn) — bấm số để mở danh sách lọc sẵn.
3. Dùng **Truy cập nhanh**: Sản phẩm, Linh kiện, Bổ sung tồn, Kiểm kê.
4. Phần **Hoạt động theo kho**: chọn loại thao tác → **Mở**.

**Kết quả:** Nắm tình trạng phiếu và tồn; điều hướng nhanh tới chức năng con.

**Lưu ý:** Cảnh báo tồn chỉ đếm SP đã đặt **Min Qty** hoặc **Critical** và đang Low/Out/Over.

---

## 2. Phiếu nhập tổng hợp (Inbound Receipts)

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

- **Confirm Receipt không hoàn tác** — kiểm tra kỹ trước khi bấm.
- Linh kiện **không** chọn trong dropdown Sản phẩm trên phiếu IN Odoo.
- Sau Confirm, **không cần** quét barcode trên IN (đã validate).

---

## 3. Phiếu nhập stock Odoo

| | |
|--|--|
| **Menu** | **Operations → Transfers → Stock Receipts (Odoo)** |
| **Ai dùng** | Thủ kho |
| **Khi nào dùng** | Chỉ nhập **sản phẩm** từ PO; hoặc cần quét mã trước khi validate |

**Các bước**

1. Tạo từ **PO** (Confirm PO → phiếu IN tự sinh) hoặc **New** thủ công.
2. Kiểm tra dòng move, số lượng.
3. *(Tuỳ chọn)* **Scan Barcode** — thêm SP theo mã (mục [18](#18-quét-mã-vạch-phiếu-nhập)).
4. **Validate** phiếu IN.

**Kết quả:** Tồn `stock` tăng; **không** nhập linh kiện Smart.

---

## 4. Nhập linh kiện lẻ (Component Receipts)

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

## 5. Danh mục & master linh kiện

### 5.1. Danh mục linh kiện

| | |
|--|--|
| **Menu** | **Products → Component Categories** hoặc **Operations → Components → Component Categories** |
| **Ai dùng** | Quản lý kho / master data |

**Các bước:** **New** → tên, cha/con (cây phân cấp) → **Save**.

### 5.2. Tạo linh kiện (master)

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

### 5.3. Xem tồn linh kiện

| | |
|--|--|
| **Menu** | **Component Stock** |

Xem: Hiện có, Có thể sử dụng, Nhập/Xuất, giá trị tồn.

### 5.4. Mã đơn vị (serial)

| | |
|--|--|
| **Menu** | **Component Units** |

Danh sách từng mã; trạng thái in stock / đã xuất. Tạo khi nhập có mã seri hoặc khởi tạo dữ liệu.

---

## 6. BOM linh kiện trên sản phẩm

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

## 7. Xuất linh kiện (Component Issue)

| | |
|--|--|
| **Menu** | **Operations → Transfers → Component Issues** hoặc **Operations → Components → Component Issues** |
| **Ai dùng** | Thủ kho / sản xuất |
| **Quyền** | Stock User |

**Bắt buộc trước Confirm:** Tab **Components** — tick **Checked** cho **từng dòng** (mọi **Issue Type**: Assembly, Production, Internal, Scrap). Còn dòng chưa tick → lỗi *"Check all material lines on the pick list before confirming"*.

**Khi tick Checked:** hệ thống ghi **Picked By** + **Picked At** trên từng dòng (= user đang đăng nhập).

**Khi Confirm:** **Confirmed By** (= user bấm Confirm); **Done Date** = thời điểm trừ tồn.

### Cách A — Từ sản phẩm (khuyến nghị)

1. Mở **sản phẩm** → tab **Components** ([mục 6](#6-bom-linh-kiện-trên-sản-phẩm)).
2. Linh kiện theo seri: chọn **Unit code(s)** trên BOM **trước** — nếu thiếu, **Create Component Issue** báo lỗi.
3. **Create Component Issue** — phiếu **Draft** + dòng từ BOM chưa xuất (mặc định **Assembly**).
4. Kiểm tra **Kho**, số lượng; seri: **Unit Codes** trên dòng phiếu (có thể bổ sung/sửa tại đây).
5. Tick **Checked** từng dòng đã lấy đủ vật tư.
6. **Confirm Issue**.

### Cách B — Tạo thủ công

1. **Component Issues → New** (loại **Production**: dùng menu **Production Pick List** — [mục 7b](#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02)).
2. Chọn **Issue Type**, **Kho**, SP (tuỳ chọn); **Production:** điền **Production Order**, **Scheduled Date**.
3. Tab **Components:** thêm **Component**, **Quantity** hoặc **Unit Codes** (mỗi mã một dòng nếu theo seri).
4. Tick **Checked** từng dòng.
5. **Confirm Issue**.

**Kết quả:** Tồn linh kiện giảm; sinh **Component Usage**; phiếu **Done** (không reset draft).

**Lưu ý**

- Thiếu tồn hoặc mã seri không **in stock** → lỗi khi Confirm.
- **Print** trên phiếu Draft để in checklist giấy.
- Tạo issue từ sản phẩm cần **kho mặc định user** ([mục 10](#10-kho-mặc-định-theo-user)).
- Lịch sản xuất / MO / đối soát chi tiết: [mục 7b](#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02).

---

## 7b. Lịch sản xuất — lấy vật tư & checklist (UC-KHO-02)

| | |
|--|--|
| **Menu** | **Operations → Transfers → Production Pick List** (hoặc **Components → Production Pick List**) |
| **Model** | Phiếu xuất linh kiện loại **Production** (`smart.component.issue`) |
| **Quản đốc / kế hoạch** | Tạo phiếu, đặt lịch, liệt kê vật tư |
| **Nhân viên lấy hàng** | Tick **Checked** từng dòng (ghi **Picked By** + **Picked At**) → **Confirm Issue** |
| **Quyền** | Stock User |

**Quy tắc Confirm:** Cùng [mục 7](#7-xuất-linh-kiện-component-issue) — tick **Checked** hết dòng; form hiển thị tiến độ **Checklist** (vd. `3/5`). **MO Odoo** không tự gắn phiếu — gõ **Production Order** tay (khớp mã MO trên MRP).

### Luồng tổng quát

```
Lệnh sản xuất (MO) → Tạo Production Pick List (draft)
→ Đặt ngày lịch + mã MO + danh sách vật tư/SL
→ NV lên kho: tick Checked từng dòng → Confirm Issue
→ Trừ tồn linh kiện + ghi Usage (ai lấy, lúc nào, bao nhiêu)
```

### Bước 1 — Quản đốc đặt lịch & lập danh sách vật tư

1. **Production Pick List → New** (mặc định loại **Production**).
2. **Scheduled Date** — thời điểm dự kiến sản xuất / lấy vật tư.
3. **Production Order** — mã lệnh sản xuất (vd. `MO/00123`, khớp MO trên Odoo MRP nếu có).
4. **Product Template / Variant** — thành phẩm cần lắp (tuỳ chọn).
5. **Warehouse** — kho xuất.
6. Tab **Components** — thêm từng **vật tư** + **số lượng** (+ **mã seri** nếu linh kiện theo đơn vị).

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

## 8. Cảnh báo tồn & bổ sung

### 8.1. Cấu hình ngưỡng

| | |
|--|--|
| **Menu** | **Products → Products** → form SP |

**Các bước:** Đặt **Min Qty**, **Max Qty**, tick **Critical** → **Save**.

### 8.2. Xem cảnh báo

| | |
|--|--|
| **Menu** | **Products → Stock Alerts** hoặc KPI **Cảnh báo tồn** trên Overview |

### 8.3. Bổ sung tồn

| | |
|--|--|
| **Menu** | **Operations → Replenishment** |

**Các bước:** Chọn SP cần mua → tạo quy tắt / đề xuất → hoặc tạo **Purchase Request** (mục 11).

---

## 9. Giao hàng, chuyển nội bộ, kiểm kê, hủy

Dùng menu Odoo chuẩn gom dưới **Kho thông minh → Operations**:

| Tính năng | Menu | Các bước tóm tắt |
|-----------|------|------------------|
| **Giao hàng** | Deliveries | Tạo/mở phiếu OUT → kiểm tra dòng → Reserve → Validate |
| **Chuyển nội bộ** | Internal | New → kho nguồn/đích → Validate |
| **Kiểm kê** | Adjustments → Physical Inventory | Tạo kiểm kê → đếm → Apply |
| **Hủy / thanh lý** | Scrap | New → SP + số lượng → Validate |

**Quyền:** Stock User; một số thao tác cần Stock Manager.

---

## 10. Kho mặc định theo user

| | |
|--|--|
| **Menu** | **Settings → Users → [User]** |
| **Trường** | **Default Warehouse (Smart Inventory)** |

**Các bước:** Chọn kho → **Save**.

**Kết quả:** SP/linh kiện mới và cảnh báo tồn gắn đúng kho của user.

---

# Phần B — Mua hàng

## 11. Đề xuất mua — vật tư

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
3. Mua hàng: **Create Purchase Order** → xử lý PO (mục [14](#14-đơn-mua--nhận-hàng-từ-po)).

**Từ chối:** **Reject** ở bất kỳ bước duyệt (trước Done).

---

## 12. Đề xuất mua — thiết bị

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

## 13. Đề xuất mua — dịch vụ

| | |
|--|--|
| **Loại** | **Service** |

**Các bước:** Giống vật tư (Submit → Dept → Purchasing Approve). Nhận hàng có thể không qua kho — tùy dòng SP trên đề xuất.

---

## 14. Đơn mua & nhận hàng từ PO

| | |
|--|--|
| **Menu PO** | **Procurement → Purchase Orders** |
| **Ai dùng** | Purchasing, Thủ kho |

**Các bước — mua hàng**

1. Từ đề xuất **Approved** → **Create Purchase Order** (hoặc tạo PO thủ công).
2. Bổ sung điều khoản, **Confirm** PO.

**Các bước — nhận SP**

**Cách 1 — Inbound (SP + linh kiện cùng lúc):** [mục 2](#2-phiếu-nhập-tổng-hợp-inbound-receipts).

**Cách 2 — Chỉ SP:** **Stock Receipts (Odoo)** → Validate [mục 3](#3-phiếu-nhập-stock-odoo).

**Kết quả:** Tồn tăng; đề xuất có thể chuyển **Done** khi nhập xong (thiết bị: kèm tạo Equipment).

---

## 15. PO mua linh kiện (cột Component)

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

## 16. RFQ, Vendor, báo cáo mua

| Menu | Công dụng | Quyền |
|------|-----------|--------|
| **Requests for Quotation** | Tạo/sửa RFQ, gửi NCC | Purchase User |
| **Purchase Orders** | Danh sách & form PO | Purchase User |
| **Vendors** | Danh mục NCC | Purchase User |
| **Reporting → Purchase Analysis** | Báo cáo mua | Purchase Manager |

**RFQ tóm tắt:** New → chọn NCC & dòng → **Send by Email** → **Confirm** chuyển PO khi chốt.

---

## 17. Import NVLSX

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

# Phần C — Barcode, sản xuất, bảo trì

## 18. Quét mã vạch phiếu nhập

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

## 19. Sản xuất (MRP)

| | |
|--|--|
| **Menu** | **Kho thông minh → Operations → Manufacturing** (hoặc nhóm tương đương) |
| **Module** | `mrp` (Odoo chuẩn) |
| **Lấy vật tư linh kiện Smart** | [§7b Production Pick List](#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02) — **không** qua MO Odoo |

**Lệnh sản xuất (MO) — tóm tắt**

1. **Manufacturing Orders → New** (hoặc từ SO).
2. Chọn **BOM**, số lượng → **Confirm**.
3. Ghi **mã MO** vào **Production Pick List** (§7b) → NV lấy vật tư linh kiện Smart.
4. **Check availability** → **Produce** / hoàn thành WO (thành phẩm Odoo).
5. Kết quả: thành phẩm nhập kho; NVL Odoo tiêu hao theo BOM MRP; linh kiện Smart trừ qua Pick List.

**Lưu ý:** Hai tầng — BOM Odoo (SP) và BOM linh kiện Smart (`smart.product.component.line`). Đối soát Usage sau khi lấy vật tư.

---

## 20. Bảo trì & thiết bị

| | |
|--|--|
| **Menu** | **Operations → Maintenance** |
| **Module** | `maintenance` |

| Tính năng | Các bước tóm tắt |
|-----------|------------------|
| **Thiết bị** | Maintenance → Equipment → New / xem từ đề xuất thiết bị |
| **Yêu cầu bảo trì** | Maintenance → Maintenance Requests → New → Gán thiết bị → Lên lịch → Done |
| **Dashboard** | Xem KPI bảo trì chuẩn Odoo |

Thiết bị từ đề xuất mua: tự sinh sau nhập kho (mục [12](#12-đề-xuất-mua--thiết-bị)).

---

# Phần D — Chấm công (Smart Attendance)

## 21. Thiết lập nhân viên chấm công

| | |
|--|--|
| **Menu** | **Employees → Employees** |
| **Ai cấu hình** | HR Manager / Attendance Administrator |

**Các bước**

1. Mở hoặc tạo **nhân viên**.
2. Tab HR: gán **Related User** (user đăng nhập Odoo của NV).
3. *(Tuỳ chọn)* **Attendance Manager** — user Officer quản lý ca NV này.
4. **Save**.

**Kết quả:** User thấy icon systray; check-in gắn đúng `hr.employee`.

**Lưu ý:** Không cài app **Attendances** (`hr_attendance`) của Odoo.

---

## 22. Cấu hình ca làm & quy tắc

### 22.1. Cài đặt nhanh

| | |
|--|--|
| **Menu** | **Settings → Smart Attendance** (app block) |
| **Quyền** | Attendance **Administrator** |

**Các bước:** Bật **Systray check in/out**; chỉnh giờ chuẩn, tolerance, chặn lễ/ngày nghỉ, **Monthly paid leave** → **Save**.

### 22.2. Cấu hình đầy đủ

| | |
|--|--|
| **Menu** | **Smart Attendance → Configuration → Work rules & schedule** |

**Các bước**

1. Chọn công ty → **Standard hours / day**, **Rule enforcement** (none / warn / strict).
2. Tab **Weekly schedule**: giờ vào/ra từng thứ.
3. **Public holidays**: **Configuration → Public holidays** → thêm ngày lễ.

**Kết quả:** Check-in áp dụng muộn/sớm, chặn hoặc cảnh báo ngoài ca.

---

## 23. Check-in / Check-out (systray)

| | |
|--|--|
| **Vị trí** | Icon đồng hồ góc phải thanh menu Odoo |
| **Ai dùng** | Mọi user đã link employee + systray bật |

**Các bước**

1. Đăng nhập Odoo.
2. Bấm icon → **Check In** khi vào ca.
3. Cuối ca → **Check Out**.

**Kết quả:** Bản ghi `smart.hr.attendance`; tính **Worked hours**, cờ **Late** / **Early leave** nếu vượt tolerance.

**Lưu ý:** Trình duyệt có thể hỏi vị trí (GPS). Chế độ **strict** có thể chặn check-in ngoài giờ/ngày lễ.

---

## 24. Sửa ca & báo cáo (HR/Officer)

| | |
|--|--|
| **Menu Overview** | **Smart Attendance → Overview** |
| **Menu cá nhân** | **Employees → My Attendances** |
| **Quyền** | Officer (NV được gán Attendance Manager), Administrator (tất cả) |

**Các bước — Officer**

1. **Overview** → mở ca → sửa **Check In/Out** (không sửa ca của chính mình trên form — dùng systray).
2. **Reporting** — xem/bộ lọc theo NV, phòng ban.

**Các bước — Administrator**

- Toàn quyền sửa/xóa (theo rule); gán **Attendance Manager** trên mọi NV.

---

## 25. Đơn nghỉ / muộn / về sớm

| | |
|--|--|
| **NV** | **Smart Attendance → My leave requests** hoặc menu dưới HR |
| **HR** | **Smart Attendance → Leave requests** |
| **Quyền duyệt** | Attendance **Officer** trở lên |

### Tạo đơn (nhân viên)

1. **New**.
2. Chọn **Type**:
   - **Monthly paid leave** — phép tháng (trừ quota).
   - **Paid / Unpaid leave** — từ ngày → đến ngày.
   - **Late arrival** — một ngày; nhập phút muộn hoặc giờ đến dự kiến.
   - **Early leave** — một ngày; nhập phút về sớm hoặc giờ về dự kiến.
3. Điền **Reason** → **Submit**.

### Duyệt (Officer)

1. Mở đơn **Submitted**.
2. **Approve** hoặc **Refuse**.
3. *(Tuỳ chọn)* **Reset to Draft** để NV sửa lại.

**Kết quả:** Đơn **Approved** — áp dụng nghiệp vụ tolerance khi chấm công (theo loại đơn).

**Lưu ý:** Submit/Approve **Monthly paid** kiểm tra số ngày còn lại trong tháng.

---

## Menu Vận hành — khi nào dùng gì?

Menu **Kho thông minh → Vận hành** (Operations) gom các thao tác hàng ngày. Dưới đây là hướng dẫn **chọn đúng chức năng** theo tình huống thực tế.

> **Ghi nhớ nhanh:** Sản phẩm Odoo (`product.product`) và **linh kiện Smart** (`smart.component`) là **hai loại tồn khác nhau**. Linh kiện **không** nằm trong phiếu IN Odoo chuẩn — dùng **Phiếu nhập tổng hợp** hoặc **Component Receipts**.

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

### 1. Chuyển kho (Transfers)

| Menu (VI) | Menu (EN) | Khi nào dùng | Không dùng khi | Ai dùng | Chi tiết |
|-----------|-----------|--------------|----------------|---------|----------|
| **Phiếu nhập tổng hợp** | Inbound Receipts | Nhận **một lần** cả sản phẩm Odoo (thép BOM, phụ kiện lưu kho) **và** linh kiện Smart; nhập từ PO có dòng linh kiện; cần in **một PDF** gom SP + linh kiện | Chỉ có SP thuần Odoo từ PO, không có linh kiện Smart | Thủ kho | [§2](#2-phiếu-nhập-tổng-hợp-inbound-receipts) |
| **Production Pick List** | Production Pick List | **Đặt lịch SX**, liệt kê vật tư theo MO; NV lên kho tick checklist → trừ tồn linh kiện; ghi **ai lấy, lúc nào, bao nhiêu** | Xuất linh kiện lắp thử / nội bộ / hỏng (dùng Component Issues) | Quản đốc tạo phiếu; NV lấy hàng Confirm | [§7b](#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02) |
| **Component Issues** | Component Issues | Xuất linh kiện loại **Assembly** (lắp SP), **Internal**, **Scrap** — không gắn lịch SX/MO | Xuất vật tư cho ca sản xuất theo MO → dùng **Production Pick List** | Thủ kho / SX | [§7](#7-xuất-linh-kiện-component-issue) |
| **Lệnh giao hàng** | Deliveries | Xuất **sản phẩm Odoo** giao khách (từ SO hoặc tạo tay); hàng đi ra ngoài công ty | Xuất linh kiện Smart (không phải product Odoo) | Thủ kho | [§9](#9-giao-hàng-chuyển-nội-bộ-kiểm-kê-hủy) |
| **Chuyển nội bộ** | Internal | Di chuyển **sản phẩm Odoo** giữa kho / vị trí trong công ty | Chuyển linh kiện Smart (chưa hỗ trợ qua phiếu nội bộ Odoo) | Thủ kho | [§9](#9-giao-hàng-chuyển-nội-bộ-kiểm-kê-hủy) |
| **Phiếu nhập stock (Odoo)** | Stock Receipts (Odoo) | Nhận **chỉ sản phẩm Odoo** từ PO; quét mã vạch SP trên phiếu IN; workflow Odoo chuẩn | Có linh kiện Smart cần nhập cùng lúc → dùng **Phiếu nhập tổng hợp** | Thủ kho | [§3](#3-phiếu-nhập-stock-odoo) |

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

### 2. Linh kiện (Components) — cùng tab Vận hành

| Menu (VI) | Khi nào dùng | Không dùng khi | Chi tiết |
|-----------|--------------|----------------|----------|
| **Production Pick List** | *(trùng mục Chuyển kho)* Lấy vật tư SX | — | [§7b](#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02) |
| **Component Issues** | *(trùng mục Chuyển kho)* Xuất linh kiện không theo lịch SX | — | [§7](#7-xuất-linh-kiện-component-issue) |
| **Component Receipts** | Chỉ nhập **linh kiện lẻ**, không có sản phẩm Odoo; nhập nhanh 1 loại linh kiện | Nhập kèm SP Odoo → dùng **Phiếu nhập tổng hợp** | [§4](#4-nhập-linh-kiện-lẻ-component-receipts) |
| **Component Stock** | Xem tồn linh kiện: hiện có, incoming, outgoing | Thao tác nhập/xuất (dùng phiếu tương ứng) | [§5](#5-danh-mục--master-linh-kiện) |
| **Component Usage** | Tra cứu **ai lấy vật tư, lúc nào, bao nhiêu**; đối soát sau Confirm | Nhập/xuất mới | [§7b](#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02) |
| **Component Units** | Quản lý **mã seri** từng chi tiết (sensor, board…) | Linh kiện tồn theo số lượng bulk | [§5](#5-danh-mục--master-linh-kiện) |
| **Component Categories** | Phân loại linh kiện (điện, ống nước, vật tư chung…) | — | [§5](#5-danh-mục--master-linh-kiện) |

---

### 3. Điều chỉnh (Adjustments)

| Menu (VI) | Menu (EN) | Khi nào dùng | Không dùng khi | Ai dùng |
|-----------|-----------|--------------|----------------|---------|
| **Kiểm kê** | Physical Inventory | Cuối kỳ / định kỳ **đếm thực tế** sản phẩm Odoo; số lệch so với hệ thống | Sửa sai do nhập/xuất nhầm phiếu → ưu tiên **Reverse** phiếu Smart hoặc phiếu đúng loại | Thủ kho / Kế toán |
| **Thanh lý** | Scrap | Hàng **hỏng, mất, hết hạn** — loại khỏi tồn sản phẩm Odoo | Linh kiện Smart hỏng → **Component Issues** loại Scrap | Thủ kho |

**Lưu ý:** Linh kiện Smart không qua menu Thanh lý Odoo. Xuất hỏng linh kiện: **Component Issues** → Issue Type = **Scrap / Damaged**.

---

### 4. Mua hàng (Procurement)

| Menu (VI) | Menu (EN) | Khi nào dùng | Không dùng khi | Ai dùng | Chi tiết |
|-----------|-----------|--------------|----------------|---------|----------|
| **Bổ sung tồn** | Replenishment | Hệ thống gợi ý **mua lại** SP dưới Min Qty; xem rule reordering | Mua linh kiện Smart (chưa có auto reorder linh kiện) | Kế hoạch / Mua hàng | [§8](#8-cảnh-báo-tồn--bổ-sung) |
| **Đề xuất mua hàng** | Purchase Requests | NV/BP **đề xuất** mua vật tư, thiết bị, dịch vụ → workflow duyệt → tạo PO | Mua gấp không qua duyệt → tạo PO trực tiếp | Requester → Duyệt → Purchasing | [§11–13](#11-đề-xuất-mua--vật-tư) |
| **Yêu cầu báo giá** | RFQ | Hỏi giá NCC trước khi chốt PO; so sánh nhiều NCC | Đã biết NCC và giá → tạo **Đơn mua hàng** luôn | Mua hàng | [§16](#16-rfq-vendor-báo-cáo-mua) |
| **Đơn mua hàng** | Purchase Orders | **Chốt mua** với NCC; Confirm PO → sinh phiếu nhập | Chưa duyệt đề xuất nội bộ (nếu công ty bắt buộc workflow) | Mua hàng | [§14](#14-đơn-mua--nhận-hàng-từ-po) |
| **Nhà cung cấp** | Vendors | Quản lý danh bạ NCC, điều khoản, liên hệ | — | Mua hàng | [§16](#16-rfq-vendor-báo-cáo-mua) |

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
| Dòng PO có cột **Component** (linh kiện Smart) | **Phiếu nhập tổng hợp** tab **Components** ([§15](#15-po-mua-linh-kiện-cột-component)) |
| Thiết bị | Nhập kho → tự tạo **Equipment** (Maintenance) |

---

### 5. Sản xuất (Manufacturing)

*Cần cài module `mrp` + `smart_manufacturing`. Linh kiện Smart **không** tự trừ qua MO Odoo — dùng **Production Pick List** song song.*

| Menu (VI) | Menu (EN) | Khi nào dùng | Liên kết Smart | Chi tiết |
|-----------|-----------|--------------|----------------|----------|
| **Lệnh sản xuất** | Manufacturing Orders | Ra lệnh SX thành phẩm Odoo; theo dõi trạng thái MO; **chọn MO** trên Pick List | Pick List → chọn **Manufacturing Order** → Load from MO | [§19](#19-sản-xuất-mrp) |
| **Định mức (BOM)** | Bills of Materials | Định nghĩa **nguyên liệu Odoo** cần cho 1 SP (Odoo MRP) | BOM linh kiện Smart = tab **Components** trên form **Sản phẩm** ([§6](#6-bom-linh-kiện-trên-sản-phẩm)) | [§19](#19-sản-xuất-mrp) |
| **Lệnh tháo dỡ** | Unbuild Orders | Tháo thành phẩm → trả nguyên liệu Odoo về kho | Không ảnh hưởng linh kiện Smart | [§19](#19-sản-xuất-mrp) |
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

### 6. Bảo trì (Maintenance)

*Cần module `maintenance`. Thiết bị thường vào hệ thống qua **Đề xuất mua Equipment**.*

| Menu (VI) | Menu (EN) | Khi nào dùng | Ai dùng | Chi tiết |
|-----------|-----------|--------------|---------|----------|
| **Bảng điều khiển** | Dashboard | Tổng quan yêu cầu BT, thiết bị cần xử lý | Quản lý BT | [§20](#20-bảo-trì--thiết-bị) |
| **Yêu cầu bảo trì** | Maintenance Requests | Máy hỏng, báo sửa, giao việc kỹ thuật | NV / Kỹ thuật | [§20](#20-bảo-trì--thiết-bị) |
| **Lịch bảo trì** | Maintenance Calendar | BT **định kỳ** (calendar view) | Quản lý BT | [§20](#20-bảo-trì--thiết-bị) |
| **Thiết bị** | Equipment | Danh sách tài sản; mã tài sản từ đề xuất Equipment | Kế toán / BT | [§12](#12-đề-xuất-mua--thiết-bị) |

---

### 7. Quét mã (bổ sung)

| Tình huống | Dùng |
|------------|------|
| Quét **sản phẩm Odoo** trên phiếu IN | **Scan Barcode** trên **Phiếu nhập stock (Odoo)** |
| Quét **mã linh kiện / seri Smart** khi nhập | **Scan Component** trên **Phiếu nhập tổng hợp** hoặc **Component Receipts** |
| Quét linh kiện trên phiếu IN Odoo | **Không được** — hệ thống báo lỗi, dùng Inbound/Component Receipt |

Chi tiết: [§18](#18-quét-mã-vạch-phiếu-nhập).

---

### 8. Hoàn tác & sửa sai

| Tình huống | Cách xử lý |
|------------|------------|
| Confirm nhầm **Phiếu nhập tổng hợp** / **Component Issue** | **Stock Manager** → điền **Reversal Reason** → **Reverse** |
| Confirm nhầm **Phiếu nhập stock Odoo** | Return trên phiếu IN Odoo hoặc Reverse Inbound (nếu qua tổng hợp) |
| Lệch tồn không rõ nguồn | **Kiểm kê** (Physical Inventory) |
| Linh kiện hỏng | **Component Issues** → Scrap (không dùng Thanh lý Odoo) |

---

## Bảng tra nhanh: chọn tính năng nào?

| Nhu cầu | Dùng |
|---------|------|
| **Không biết chọn menu nào** | Đọc [Menu Vận hành — khi nào dùng gì?](#menu-vận-hành--khi-nào-dùng-gì) |
| Nhập SP + linh kiện một phiếu | **Inbound Receipts** / Phiếu nhập tổng hợp |
| Chỉ nhập SP từ PO | **Stock Receipts** hoặc Inbound tab Products |
| Chỉ nhập linh kiện | **Component Receipts** hoặc Inbound tab Components |
| Xuất linh kiện lắp máy (không MO) | **Component Issues** → Assembly |
| Đặt lịch SX, NV lấy vật tư, checklist | **Production Pick List** → [§7b](#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02) |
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

## Phụ lục A — Phân quyền

**Settings → Users → Groups**

| Nhóm | Quyền chính |
|------|-------------|
| **Requester** | Tạo / gửi đề xuất mua |
| **Department Manager** | Duyệt cấp bộ phận (**Dept. Approve**) |
| **Board / Director** | Duyệt đề xuất **thiết bị** (**Director Approve**) |
| **Purchasing** | Duyệt cuối (**Approve Purchasing**), tạo PO, import NVLSX |
| **Warehouse Operator** | Thủ kho (kế thừa Stock User) |

Mọi **Internal User** mặc định có quyền **Requester**.

**Quan trọng — khác với quyền Odoo (tab Access Rights trên user):**

| Quyền Odoo (tab user) | Có duyệt Smart Purchase Request? |
|-----------------------|----------------------------------|
| **Purchase → Administrator** | Có **Dept. Approve** + **Approve (Purchasing)** (từ smart_procurement) |
| **Purchase → User** | Không — cần thêm nhóm **Purchasing** (Smart Procurement) |
| **Inventory → Administrator** | Không liên quan duyệt mua |

Nhóm Smart Procurement nằm ở **Settings → Users → tab Groups** (category **Smart Procurement**), không hiện cùng block INVENTORY/PURCHASE trên form user.

**Đề xuất thiết bị:** cần thêm **Board / Director** bấm **Director Approve** trước **Approve (Purchasing)**.

**Workflow nút duyệt:**

| Trạng thái | Nút hiện | Nhóm cần |
|------------|----------|----------|
| Submitted | **Dept. Approve** | Department Manager |
| Dept Approved (vật tư/dịch vụ) | **Approve (Purchasing)** | Purchasing |
| Dept Approved (thiết bị) | **Director Approve** | Board / Director |
| Director Approved (thiết bị) | **Approve (Purchasing)** | Purchasing |
| Approved | **Create PO** | Purchasing |

Sau khi cập nhật module `smart_procurement`: **đăng xuất → đăng nhập lại** (hoặc Ctrl+F5) để session nhận nhóm mới.

**Smart Attendance:** cần `hr` + `smart_attendance`; mỗi NV có **Related User** trên `hr.employee`. Nhóm **Attendance Officer** duyệt đơn nghỉ.

---

## Phụ lục B — Model & menu tham khảo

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

### Trường mở rộng trên sản phẩm

| Trường | Ý nghĩa |
|--------|---------|
| `smart_min_qty` / `smart_max_qty` | Ngưỡng tồn |
| `smart_is_critical` | Hàng quan trọng |
| `smart_warehouse_id` | Kho tính tồn |
| `smart_component_line_ids` | BOM linh kiện |

---

## Phụ lục C — Luồng nghiệp vụ tổng hợp

### Nhập kho từ mua hàng

```
Đề xuất mua → Duyệt → PO → Inbound Receipt (Products + Components) → Confirm Receipt
    → stock.picking (done) + smart.component.receipt (done)
```

### Lấy vật tư sản xuất (UC-KHO-02)

```
BOM trên sản phẩm → Production Pick List (lịch + MO) → tick Checked → Confirm Issue
→ Component Usage (ai lấy, lúc nào, bao nhiêu) → tồn linh kiện ↓
```

Chi tiết: [mục 7b](#7b-lịch-sản-xuất--lấy-vật-tư--checklist-uc-kho-02).

### Thiết bị từ đề xuất

```
Đề xuất Equipment → Duyệt (kể cả Giám đốc) → PO → Nhập kho → Tạo Equipment trong Maintenance
```

---

## Phụ lục D — Xử lý sự cố thường gặp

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
| Giao diện lúc Anh lúc Việt | Chưa upgrade / chưa chọn `vi_VN` | [mục 0.3](#03-ngôn-ngữ-tiếng-việt) |
| Linh kiện không có trên phiếu IN | Đúng thiết kế | Dùng tab **Components** trên **Inbound Receipts** |

---

## Phụ lục E — Cấu trúc thư mục addon

```
addons/
├── smart_inventory/       # Kho, linh kiện, phiếu nhập/xuất, overview
├── smart_procurement/     # Menu PO + security
├── smart_purchase_request/  # Đề xuất mua + NVLSX
├── smart_manufacturing/   # Menu MRP + Maintenance
├── smart_barcode/         # Quét mã trên stock.picking
├── smart_attendance/      # Chấm công + đơn nghỉ
└── hello_odoo/            # Demo
```

---

## Phụ lục F — Phiên bản module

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
