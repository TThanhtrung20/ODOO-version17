# Odoo Tutorial — Smart ERP

Triển khai Odoo 18 (Docker) với bộ addon **Smart** cho kho, mua hàng, sản xuất và bảo trì.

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

## Cập nhật sau khi sửa code

```bash
docker exec odoo odoo -u smart_inventory,smart_procurement,smart_purchase_request,smart_manufacturing,smart_barcode -d odoo_tutorial --stop-after-init
docker restart odoo
```

Chi tiết: [HUONG_DAN_HE_THONG.md](./HUONG_DAN_HE_THONG.md)
