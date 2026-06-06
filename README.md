# Odoo Tutorial — Smart ERP

Triển khai Odoo **17 hoặc 18** (Docker) với bộ addon **Smart**: kho, mua hàng, sản xuất, bảo trì và **chấm công**.

Trong `docker-compose.yml` đổi `image: odoo:17` hoặc `odoo:18`. Addon dùng view `tree` và version dạng `9.3.3` / `2.2.1` (Odoo tự gắn tiền tố `17.0` / `18.0`).

**Mỗi major version cần database riêng** — DB `odoo_tutorial` tạo trên Odoo 18 không mở được trên 17 (lỗi schema, ví dụ `res_partner.date`). Khi hạ bản: tạo DB mới hoặc restore backup đúng phiên bản.

Sau khi đổi image Odoo: `docker compose up -d`, nâng cấp module (`-u`), trình duyệt **Ctrl+Shift+R** (xóa cache web, đặc biệt khi vừa hạ từ 18).

## Tài liệu

| File | Nội dung |
|------|----------|
| **[HUONG_DAN_SU_DUNG.md](./HUONG_DAN_SU_DUNG.md)** | **Hướng dẫn Smart ERP** — cài đặt, thao tác, [menu Vận hành khi nào dùng gì](./HUONG_DAN_SU_DUNG.md#menu-vận-hành--khi-nào-dùng-gì), xử lý lỗi |
| **[CHUC_NANG_VA_LUONG.md](./CHUC_NANG_VA_LUONG.md)** | Đánh giá chức năng, luồng tổng hợp, module Apps cần bật |
| **[inventory.md](./inventory.md)** | Tài liệu nghiệp vụ (use case, vai trò, luồng UC) |

## Khởi động nhanh

```bash
docker compose up -d
```

| Dịch vụ | URL / cổng |
|---------|------------|
| Odoo | http://localhost:8069 |
| PostgreSQL (host) | `localhost:17083` |

Database mặc định: **`odoo_tutorial`** (`PGDATABASE` trong `docker-compose.yml`). Addon Smart chỉ cài trên DB này — không dùng DB `odoo` mặc định của Postgres.

### Module Odoo chuẩn (cài qua Apps)

- **Inventory** (`stock`), **Purchase** (`purchase`, `purchase_stock`)
- **Manufacturing** (`mrp`), **Maintenance** (`maintenance`) — nếu dùng sản xuất / thiết bị
- **Employees** (`hr`) — bắt buộc cho **Smart Attendance**

## Module addon

| Module | Mô tả |
|--------|--------|
| `smart_inventory` | Kho thông minh: phiếu nhập tổng hợp, **Production Pick List** (lấy vật tư SX + checklist), dashboard, i18n `vi_VN` |
| `smart_procurement` | Menu mua hàng + nhóm quyền |
| `smart_purchase_request` | Đề xuất mua / thiết bị + import NVLSX |
| `smart_manufacturing` | Menu sản xuất & bảo trì |
| `smart_barcode` | Quét mã trên phiếu nhập stock (Community, không cần app Barcode trả phí) |
| `smart_attendance` | Chấm công check-in/out trên `hr.employee`, ca làm, ngày lễ, **đơn nghỉ / đi muộn / về sớm**, menu systray |
| `smart_hr` | *(deprecated, `installable: False`)* — dùng **HR chuẩn** + `smart_attendance` |
| `hello_odoo` | Demo (tùy chọn) |

## Cập nhật sau khi sửa code

Tất cả module Smart:

```bash
docker exec odoo odoo \
  -u smart_inventory,smart_procurement,smart_purchase_request,smart_manufacturing,smart_barcode,smart_attendance \
  -d odoo_tutorial -c /etc/odoo/odoo.conf --stop-after-init
docker restart odoo
```

Chỉ chấm công:

```bash
docker exec odoo odoo -u smart_attendance -d odoo_tutorial -c /etc/odoo/odoo.conf --stop-after-init
docker restart odoo
```

Script mẫu (một module): `scripts/upgrade.sh`

Kiểm thử tích hợp (trong container):

```bash
odoo shell -d odoo_tutorial --no-http < scripts/test_smart_workflow.py
odoo shell -d odoo_tutorial --no-http < scripts/test_smart_attendance.py
```

**Đọc theo nhu cầu:** hướng dẫn đầy đủ → [HUONG_DAN_SU_DUNG.md](./HUONG_DAN_SU_DUNG.md) · UC nghiệp vụ → [inventory.md](./inventory.md)
