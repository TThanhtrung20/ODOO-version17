import xmlrpc.client
from datetime import datetime, timedelta

# Kết nối
common = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/common')
uid = common.authenticate('odoo_tutorial', 'admin@example.com', 'admin123', {})
models = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/object')

print("=== CHUẨN HÓA DỮ LIỆU INVENTORY ===\n")

# Lấy tất cả products
products = models.execute_kw('odoo_tutorial', uid, 'admin123', 'product.product', 'search_read', 
    [[['type', '=', 'product']]], 
    {'fields': ['id', 'name', 'default_code', 'qty_available', 'smart_min_qty', 'smart_max_qty', 'smart_is_critical', 'categ_id'], 'limit': 100})

print(f"📦 Total sản phẩm: {len(products)}\n")

# Phân tích và tính toán min/max cho từng sản phẩm
updates = []
for p in products:
    current_qty = p['qty_available']
    has_threshold = p['smart_min_qty'] > 0 or p['smart_is_critical']
    
    if not has_threshold:
        # Tính min/max dựa trên logic hợp lý
        if current_qty > 0:
            # Sản phẩm có tồn kho -> dùng để làm reference
            min_qty = max(2, int(current_qty * 0.2))  # 20% tồn kho hiện tại
            max_qty = int(current_qty * 0.8) if current_qty < 50 else 50
        else:
            # Không có tồn kho -> đặt min/max tiêu chuẩn dựa danh mục
            min_qty = 2
            max_qty = 10
        
        updates.append({
            'id': p['id'],
            'code': p['default_code'],
            'name': p['name'],
            'current_qty': current_qty,
            'new_min': min_qty,
            'new_max': max_qty
        })

print(f"🔧 Cần cập nhật: {len(updates)} sản phẩm\n")

# Hiển thị preview
print("=== PREVIEW CẬP NHẬT ===")
print(f"{'Code':<15} {'Name':<25} {'Current':<8} {'New Min':<8} {'New Max':<8}")
print("-" * 70)
for u in updates[:10]:
    print(f"{u['code']:<15} {u['name']:<25} {u['current_qty']:<8.0f} {u['new_min']:<8} {u['new_max']:<8}")

if len(updates) > 10:
    print(f"... và {len(updates)-10} sản phẩm khác\n")

# Thực hiện cập nhật
print(f"\n📝 Đang cập nhật {len(updates)} sản phẩm...")
success = 0
for u in updates:
    try:
        models.execute_kw('odoo_tutorial', uid, 'admin123', 'product.product', 'write',
            [[u['id']], {
                'smart_min_qty': u['new_min'],
                'smart_max_qty': u['new_max'],
                'smart_is_critical': False,
                'smart_note': 'Auto-standardized'
            }])
        success += 1
    except Exception as e:
        print(f"  ✗ Lỗi cập nhật {u['code']}: {str(e)[:50]}")

print(f"\n✅ Thành công: {success}/{len(updates)}")

# Kiểm tra lại
all_products = models.execute_kw('odoo_tutorial', uid, 'admin123', 'product.product', 'search_read', 
    [[['type', '=', 'product']]], 
    {'fields': ['smart_min_qty', 'smart_max_qty'], 'limit': 100})
with_threshold = len([p for p in all_products if p['smart_min_qty'] > 0 or p['smart_max_qty'] > 0])
print(f"\n📊 Kết quả cuối cùng: {with_threshold}/{len(all_products)} sản phẩm có threshold")
