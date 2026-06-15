# Changelog - Smart Manufacturing

## Version 1.0.2 (2026-06-06)

### ✨ Tính năng mới

- **Tự động load Components từ BOM**: Khi tạo Manufacturing Order mới và chọn sản phẩm + BOM, danh sách linh kiện sẽ tự động hiển thị trong tab "Components" mà không cần phải confirm MO trước
- **Enhanced UI cho Components tab**: 
  - Thêm icon 📦 để dễ nhận biết
  - Hiển thị thông báo helper khi chưa có components
  - Hiển thị số lượng components đã load
- **Cải thiện trải nghiệm người dùng**: Giảm số bước thao tác, người dùng có thể xem ngay danh sách linh kiện cần dùng

### 🔧 Cải tiến kỹ thuật

- Override `_onchange_product_id_auto_load_components()` để tự động load components
- Override `create()` method để đảm bảo components được load ngay cả khi tạo MO qua API
- Thêm view inheritance để enhance UI

### 📝 Files thay đổi

- `models/mrp_production.py` - NEW
- `views/mrp_production_views.xml` - NEW
- `models/__init__.py` - Updated
- `__manifest__.py` - Updated to v1.0.2

## Version 1.0.1

### Tính năng ban đầu

- Integration với Smart Inventory
- Component Issue tracking cho Manufacturing Orders
- Maintenance Equipment management

## Version 1.0.0

- Initial release
- Basic MRP and Maintenance features
