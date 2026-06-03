# Hướng dẫn sử dụng từng tính năng

Tài liệu thao tác từng chức năng Smart ERP trên Odoo. Mỗi mục gồm: **menu**, **ai dùng**, **các bước**, **kết quả**, **lưu ý**.

| Tài liệu khác | Dùng khi |
|---------------|----------|
| [CHUC_NANG_VA_LUONG.md](./CHUC_NANG_VA_LUONG.md) | Đánh giá sẵn sàng, luồng tổng hợp, module cần bật |
| [HUONG_DAN_HE_THONG.md](./HUONG_DAN_HE_THONG.md) | Cài đặt Docker, phân quyền, xử lý lỗi |
| [inventory.md](./inventory.md) | Use case nghiệp vụ (UC) |

**Database:** `odoo_tutorial` · **URL:** http://localhost:8069

---

## Mục lục

### Kho thông minh
1. [Tổng quan kho (Overview)](#1-tổng-quan-kho-overview)
2. [Phiếu nhập tổng hợp](#2-phiếu-nhập-tổng-hợp-inbound-receipts)
3. [Phiếu nhập stock Odoo](#3-phiếu-nhập-stock-odoo)
4. [Nhập linh kiện lẻ](#4-nhập-linh-kiện-lẻ-component-receipts)
5. [Danh mục & master linh kiện](#5-danh-mục--master-linh-kiện)
6. [BOM linh kiện trên sản phẩm](#6-bom-linh-kiện-trên-sản-phẩm)
7. [Xuất linh kiện (Component Issue)](#7-xuất-linh-kiện-component-issue)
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
4. **Receive** (xác nhận nhập).

**Kết quả:** Tồn linh kiện tăng; mã `CPR/…`.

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
| **Tab** | **Smart Components** (hoặc tương đương trên form SP) |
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
| **Menu** | **Operations → Components → Component Issues** |
| **Ai dùng** | Thủ kho / sản xuất |

### Cách A — Từ sản phẩm (khuyến nghị)

1. Mở **sản phẩm** có BOM linh kiện.
2. **Create Component Issue** — hệ thống tạo phiếu draft + dòng từ BOM chưa xuất.
3. Kiểm tra kho, số lượng, mã seri (nếu có).
4. **Confirm Issue**.

### Cách B — Tạo thủ công

1. **Component Issues → New**.
2. Chọn **Issue Type** (Assembly / Production / Internal / Scrap), **Kho**, SP (tuỳ chọn).
3. Tab dòng: thêm **Component**, qty, **Unit codes** (nếu theo seri).
4. **Confirm Issue**.

**Kết quả:** Tồn linh kiện giảm; sinh **Component Usage**; phiếu **Done** (không reset draft).

**Lưu ý:** Thiếu tồn hoặc thiếu mã seri → lỗi khi Confirm. Dùng **Print** để in phiếu xuất.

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

**Lệnh sản xuất (MO) — tóm tắt**

1. **Manufacturing Orders → New** (hoặc từ SO).
2. Chọn **BOM**, số lượng → **Confirm**.
3. **Check availability** → **Produce** / hoàn thành WO.
4. Kết quả: thành phẩm nhập kho; NVL tiêu hao theo BOM Odoo.

**Lưu ý:** Linh kiện Smart xuất qua **Component Issue**, không qua MO Odoo trừ khi đã map SP Odoo.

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

## Bảng tra nhanh: chọn tính năng nào?

| Nhu cầu | Dùng |
|---------|------|
| Nhập SP + linh kiện một phiếu | **Inbound Receipts** |
| Chỉ nhập SP từ PO | **Stock Receipts** hoặc Inbound tab Products |
| Chỉ nhập linh kiện | **Component Receipts** hoặc Inbound tab Components |
| Xuất linh kiện lắp máy | **Component Issue** (từ SP hoặc thủ công) |
| Mua linh kiện qua PO | PO cột **Component** → Inbound tab Components |
| Đề xuất → PO → nhập | **Purchase Requests** → PO → Inbound/Stock |
| Thiết bị + tài sản | Đề xuất **Equipment** + Director → nhập → Equipment |
| Quét mã hàng Odoo | **Scan Barcode** trên phiếu IN |
| Chấm công | Systray + **Smart Attendance** |
| Sản xuất / sửa chữa | Menu **Manufacturing** / **Maintenance** (Odoo chuẩn) |

---

*Cập nhật theo addon trong `addons/smart_*`. Báo lỗi thao tác: [HUONG_DAN_HE_THONG.md §10](./HUONG_DAN_HE_THONG.md).*
