# Odoo Tutorial — Smart ERP

Triển khai Odoo **17 hoặc 18** (Docker) với bộ addon **Smart** cho kho, mua hàng, sản xuất và bảo trì.

Trong `docker-compose.yml` đổi `image: odoo:17` hoặc `odoo:18`. Addon dùng view `tree` và version dạng `9.3.2` (Odoo tự gắn `17.0` / `18.0`).

**Mỗi major version cần database riêng** — DB `odoo_tutorial` tạo trên Odoo 18 không mở được trên 17 (lỗi schema, ví dụ `res_partner.date`). Trên 17: tạo DB mới hoặc restore backup 17.

Sau khi đổi bản: `docker compose up -d` rồi `-u` module; trình duyệt **Ctrl+Shift+R** (xóa cache web Odoo 18 nếu vừa hạ từ 18).

## Tài liệu

| File | Nội dung |
|------|----------|
| **[HUONG_DAN_HE_THONG.md](./HUONG_DAN_HE_THONG.md)** | Chức năng đã có, hướng dẫn sử dụng, phân quyền, xử lý lỗi |
| **[inventory.md](./inventory.md)** | Tài liệu nghiệp vụ (use case, vai trò, luồng UC) |

## Khởi động nhanh

```bash
docker compose up -d
```

Truy cập: http://localhost:8069

## Module addon

- `smart_inventory` — Kho thông minh: **phiếu nhập tổng hợp** (sản phẩm + linh kiện), dashboard, i18n Việt
- `smart_procurement` — Menu mua hàng + quyền
- `smart_purchase_request` — Đề xuất mua / thiết bị + import NVLSX
- `smart_manufacturing` — Sản xuất & bảo trì
- `smart_barcode` — Quét mã trên phiếu nhập stock
- `smart_hr` — Nhân viên, phòng ban, chức vụ (thay thế `hr` để tùy biến)
- `smart_attendance` — Chấm công check-in/out (thay thế `hr_attendance`)

## Cập nhật sau khi sửa code

```bash
docker exec odoo odoo -u smart_inventory,smart_procurement,smart_purchase_request,smart_manufacturing,smart_barcode,smart_hr,smart_attendance -d odoo_tutorial --stop-after-init
docker restart odoo
```

Chi tiết: [HUONG_DAN_HE_THONG.md](./HUONG_DAN_HE_THONG.md)
