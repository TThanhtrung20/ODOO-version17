# TÀI LIỆU NGHIỆP VỤ HỆ THỐNG ODOO

## 1. Thông tin tài liệu

### Tên dự án

Triển khai hệ thống ERP Odoo quản lý Kho, Mua hàng, Thiết bị và Sản xuất

### Mục tiêu

Xây dựng hệ thống quản lý tập trung giúp doanh nghiệp:

* Quản lý nhập xuất tồn kho
* Quản lý mua hàng
* Quản lý đề xuất thiết bị
* Quản lý sản xuất
* Theo dõi vật tư, nguyên vật liệu
* Kiểm soát chi phí và tồn kho
* Tự động hóa quy trình phê duyệt

---

# 2. Phạm vi triển khai

## Module

### Inventory

Quản lý kho

### Purchase

Quản lý mua hàng

### Manufacturing (MRP)

Quản lý sản xuất

### Maintenance

Quản lý thiết bị

### Approvals

Quản lý phê duyệt

### Contacts

Quản lý nhà cung cấp

---

## Quy ước tồn kho (Smart ERP)

Hệ thống có **hai sổ tồn độc lập**:

| Sổ | Model | Tăng khi | Giảm khi |
|----|-------|----------|----------|
| **Sản phẩm Odoo** | `product.product` / `stock.quant` | Validate phiếu IN, MO Produce… | Deliveries, Scrap, MO tiêu hao… |
| **Linh kiện Smart** | `smart.component` | Confirm **Inbound** (tab Components) / **Component Receipts** | Confirm **Component Issue** / **Production Pick List** |

**Cột tồn linh kiện:** On Hand (thực tế) · Available (= On Hand − Outgoing) · Incoming (phiếu nhập Draft) · Outgoing (Issue Draft + BOM SP chưa Issued).

**Tài liệu đầy đủ:** [HUONG_DAN_SU_DUNG.md §1b](./HUONG_DAN_SU_DUNG.md#sec-1b).

---

## Vai trò

### Nhân viên

Quyền:

* Tạo đề xuất
* Xem dữ liệu liên quan

### Trưởng bộ phận

Quyền:

* Duyệt đề xuất
* Duyệt yêu cầu mua

### Phòng mua hàng

Quyền:

* Lấy báo giá
* Tạo đơn mua hàng

### Thủ kho

Quyền:

* Nhập kho
* Xuất kho
* Kiểm kê

### Quản đốc sản xuất

Quyền:

* Tạo lệnh sản xuất
* Xác nhận hoàn thành sản xuất

### Ban giám đốc

Quyền:

* Duyệt ngân sách
* Xem báo cáo

---

# 4. Nghiệp vụ quản lý kho

## UC-KHO-01: Nhập kho từ mua hàng

### Mô tả

Nhập vật tư từ nhà cung cấp — gồm **sản phẩm Odoo** (thép BOM, hàng hóa) và **linh kiện Smart Inventory** (vật tư theo mã linh kiện / serial).

### Luồng xử lý (triển khai)

**Cách 1 — Phiếu nhập tổng hợp (khuyến nghị, `smart.inbound.receipt`):**

Đề xuất mua / PO (tuỳ chọn)
↓
Nhà cung cấp giao hàng
↓
Thủ kho tạo **Inbound Receipt** (Kho thông minh → Transfers)
↓
Tab Products: sản phẩm + SL | Tab Components: linh kiện + SL hoặc mã đơn vị
↓
**Confirm Receipt**
↓
Tự sinh: `stock.picking` (done) + `smart.component.receipt` (done)
↓
Tồn sản phẩm ↑ (stock) và tồn linh kiện ↑ (smart.component)

**Cách 2 — Chỉ sản phẩm qua Odoo chuẩn:**

PO → Phiếu IN (`stock.picking`) → Validate → Tồn sản phẩm ↑

**Cách 3 — Chỉ linh kiện:**

**Component Receipts** hoặc nút **Receive** trên form linh kiện

### Thông tin phiếu nhập tổng hợp

| Trường | Mô tả |
|--------|--------|
| Mã phiếu | `INB/YYYY/xxxxx` |
| Nhập từ | Nhà cung cấp (`res.partner`) |
| Kho / Loại thao tác | `stock.warehouse`, incoming picking type |
| Ngày | Scheduled date |
| Chứng từ gốc | PO, phiếu giao hàng, … |
| Dòng Products | `product.product`, số lượng, UoM |
| Dòng Components | `smart.component`, số lượng hoặc danh sách mã đơn vị |

### Kết quả

* Tăng tồn **sản phẩm** (stock.quant) khi có dòng Products
* Tăng tồn **linh kiện** (`qty_on_hand` hoặc `smart.component.unit`) khi có dòng Components
* Liên kết chứng từ con: phiếu IN Odoo, phiếu CPR từng linh kiện
* Hướng dẫn thao tác: [HUONG_DAN_SU_DUNG.md §2](./HUONG_DAN_SU_DUNG.md#sec-2)

---

## UC-KHO-02: Xuất kho sản xuất

### Mục đích

Xuất nguyên vật liệu / linh kiện Smart phục vụ sản xuất; ghi nhận **vật tư nào, số lượng bao nhiêu, ai lấy, thời điểm nào**, có **checklist** trước khi trừ tồn.

### Triển khai hệ thống

| Hạng mục | Giá trị |
|----------|---------|
| Menu | **Production Pick List** (Kho thông minh → Operations → Transfers) |
| Model | `smart.component.issue` (loại **Production**) |
| Lịch sử | `smart.component.usage` — cột **Picked By**, **Date**, **Production Order** |
| Hướng dẫn thao tác | [HUONG_DAN_SU_DUNG.md §19](./HUONG_DAN_SU_DUNG.md#sec-19) (workflow) · [§7b](./HUONG_DAN_SU_DUNG.md#sec-7b) (Pick List) |

### Vai trò

| Vai trò | Việc làm |
|---------|----------|
| Quản đốc sản xuất | Tạo phiếu draft; chọn MO → **Load from MO**; đặt lịch |
| Nhân viên lấy hàng | Tick **Checked** từng dòng → **Confirm Picked Lines** / **Confirm All** |
| Thủ kho / kế toán | Đối soát **Component Usage** |

### Luồng

```
Lệnh sản xuất (MO Confirm)
    ↓
Production Pick List (Draft) — Load from MO + Scheduled Date
    ↓
Nhân viên lên kho — tick Checked từng dòng
    ↓
Confirm Picked Lines (Partial) hoặc Confirm All (Done)
    ↓
Trừ tồn linh kiện + ghi Usage
```

### Dữ liệu ghi nhận

| Thông tin | Nguồn |
|-----------|--------|
| Vật tư | Dòng Components / `smart.component.usage.component_id` |
| Số lượng | `quantity` hoặc mã seri |
| Người lấy | **Picked By** trên dòng (`picked_by_id` khi tick Checked) + **Component Usage** |
| Thời điểm | **Picked At** trên dòng / `date` (Usage) / `date_done` (phiếu khi Confirm) |
| Người xác nhận | **Confirmed By** (`user_id` khi Confirm) |
| Lệnh SX | **Production Order** |

### Checklist hoàn tất

- [ ] Phiếu trạng thái **Done**
- [ ] Mọi dòng vật tư đã tick **Checked** trước Confirm (tiến độ **Checklist** = đủ, vd. `5/5`)
- [ ] Mỗi dòng có **Picked By** và **Picked At** (tab Pick History sau Done)
- [ ] Tồn linh kiện giảm đúng (**Component Stock**)
- [ ] **Component Usage** có đủ: vật tư, SL, Picked By, Date, MO
- [ ] BOM sản phẩm: cột **Issued** đã tick (nếu xuất từ BOM)

### Kết quả

* Giảm tồn linh kiện Smart (`smart.component`)
* Lịch sử truy vết đầy đủ trên **Component Usage**
* Không xóa sau Confirm — dùng **Reverse** (Stock Manager) để hoàn tồn

### Hạn chế / bổ sung (v9.4+)

* **MO Odoo:** chọn **Manufacturing Order** trên phiếu → **Load from MO** (cần `smart_manufacturing`)
* **Lấy từng phần:** **Confirm Picked Lines** — trạng thái **Partially Picked** khi còn dòng chưa lấy
* **Hoàn tác:** Stock Manager → **Reversal Reason** → **Reverse** (khôi phục tồn + audit)
* **Quét linh kiện:** **Scan Component** trên Inbound / Component Receipt (`smart_barcode` 1.0.2+)

---

## UC-KHO-03: Xuất kho bán hàng

### Luồng

Sales Order
↓
Phiếu xuất kho
↓
Giao hàng
↓
Hoàn tất

---

## UC-KHO-04: Điều chuyển kho

### Ví dụ

Kho tổng
↓
Kho sản xuất

### Kết quả

* Giảm tồn kho kho nguồn
* Tăng tồn kho kho đích

---

## UC-KHO-05: Kiểm kê kho

### Chức năng

* Kiểm kê định kỳ
* Kiểm kê đột xuất

### Kết quả

* Tính chênh lệch
* Sinh phiếu điều chỉnh

---

# 5. Nghiệp vụ mua hàng

## UC-PUR-01: Đề xuất mua hàng

### Người tạo

* Nhân viên
* Bộ phận sản xuất
* Bộ phận kỹ thuật

### Thông tin

* Mã đề xuất
* Loại vật tư
* Số lượng
* Lý do
* Ngày cần

### Workflow

Nhân viên
↓
Trưởng bộ phận
↓
Phòng mua hàng

---

## UC-PUR-02: Yêu cầu báo giá

### Thao tác

* Chọn nhiều nhà cung cấp
* Gửi yêu cầu báo giá

### Kết quả

Lưu:

* Giá
* Thời gian giao hàng
* Điều kiện thanh toán

---

## UC-PUR-03: So sánh báo giá

### Tiêu chí

* Giá thấp nhất
* Thời gian giao hàng
* Chất lượng NCC
* Lịch sử giao dịch

---

## UC-PUR-04: Tạo đơn mua hàng

### Thông tin

* Nhà cung cấp
* Hàng hóa
* Giá
* Thuế
* Điều khoản thanh toán

### Kết quả

Sinh Purchase Order

---

## UC-PUR-05: Nhận hàng

### Các trường hợp

* Nhận đủ
* Nhận thiếu
* Nhận nhiều lần

### Kết quả

Sinh phiếu nhập kho

---

# 6. Nghiệp vụ quản lý thiết bị

## UC-EQP-01: Đề xuất mua thiết bị

### Ví dụ

* Máy tính
* Máy in
* Máy CNC
* Thiết bị IoT

### Workflow

Nhân viên
↓
Trưởng bộ phận
↓
Ban giám đốc
↓
Mua hàng

---

## UC-EQP-02: Quản lý danh mục thiết bị

Thông tin:

* Mã thiết bị
* Tên thiết bị
* Model
* Serial
* Ngày mua
* Nhà cung cấp
* Giá trị

---

## UC-EQP-03: Theo dõi tình trạng

Trạng thái:

* Hoạt động
* Đang bảo trì
* Hư hỏng
* Thanh lý

---

## UC-EQP-04: Bảo trì thiết bị

### Loại bảo trì

* Định kỳ
* Đột xuất

### Kết quả

Lưu lịch sử bảo trì

---

# 7. Nghiệp vụ sản xuất

## UC-MRP-01: Quản lý BOM

### Mục tiêu

Xây dựng định mức nguyên vật liệu.

Ví dụ:

Sản phẩm: Bàn làm việc

Nguyên liệu:

* Gỗ MDF: 2 tấm
* Sơn: 1 lít
* Ốc vít: 20 cái

---

## UC-MRP-02: Kế hoạch sản xuất

### Đầu vào

* Đơn hàng
* Dự báo nhu cầu

### Đầu ra

Lệnh sản xuất

---

## UC-MRP-03: Tạo lệnh sản xuất

Thông tin:

* Mã MO
* Sản phẩm
* Số lượng
* BOM
* Ngày bắt đầu
* Ngày hoàn thành

---

## UC-MRP-04: Xuất nguyên vật liệu

### Kiểm tra

* Tồn kho đủ

Nếu không đủ:

* Tạo đề xuất mua

---

## UC-MRP-05: Thực hiện sản xuất

Các công đoạn:

1. Chuẩn bị
2. Gia công
3. Lắp ráp
4. Kiểm tra
5. Đóng gói

---

## UC-MRP-06: Nhập kho thành phẩm

### Kết quả

* Tăng tồn thành phẩm
* Hoàn thành MO

---

## UC-MRP-07: Theo dõi hao hụt

Ví dụ:

Xuất:
100kg thép

Sử dụng:
95kg

Hao hụt:
5kg

Lưu báo cáo hao hụt

---

# 8. Cảnh báo tự động

## Tồn kho thấp

Điều kiện:

Tồn kho < Min Stock

Hệ thống:

* Gửi email
* Tạo đề xuất mua

---

## Thiết bị sắp bảo trì

Điều kiện:

Còn 7 ngày tới lịch bảo trì

Hệ thống gửi thông báo

---

## Đơn mua hàng quá hạn

Điều kiện:

Nhà cung cấp chưa giao đúng hạn

Hệ thống gửi cảnh báo

---

# 9. Báo cáo

## Báo cáo kho

* Nhập xuất tồn
* Tồn kho theo ngày
* Thẻ kho
* Hàng tồn lâu

## Báo cáo mua hàng

* Tổng giá trị mua
* Mua theo NCC
* Giá mua trung bình

## Báo cáo sản xuất

* Sản lượng
* Hiệu suất
* Hao hụt
* Chi phí sản xuất

## Báo cáo thiết bị

* Danh sách thiết bị
* Thiết bị bảo trì
* Thiết bị hỏng

---

# 10. KPI hệ thống

## Kho

* Tỷ lệ chính xác tồn kho ≥ 98%

## Mua hàng

* Thời gian xử lý đề xuất ≤ 2 ngày

## Sản xuất

* Tỷ lệ hoàn thành kế hoạch ≥ 95%

## Thiết bị

* Tỷ lệ downtime ≤ 5%

---

# 11. Mapping Module Odoo

Inventory

* Kho
* Nhập xuất tồn
* Điều chuyển

Purchase

* Đề xuất mua
* Đơn mua

Manufacturing

* BOM
* MO
* Work Center

Maintenance

* Thiết bị
* Bảo trì

Approvals

* Quy trình duyệt

Contacts

* Nhà cung cấp

Documents

* Lưu hồ sơ chứng từ

Spreadsheet

* Dashboard báo cáo
