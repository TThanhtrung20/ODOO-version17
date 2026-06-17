import xmlrpc.client

# Kết nối
common = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/common')
uid = common.authenticate('odoo_tutorial', 'admin@example.com', 'admin123', {})
models = xmlrpc.client.ServerProxy('http://localhost:8069/xmlrpc/2/object')

# Lấy tất cả products
products = models.execute_kw('odoo_tutorial', uid, 'admin123', 'product.product', 'search_read', 
    [[['type', '=', 'product']]], 
    {'fields': ['id', 'name', 'default_code', 'qty_available', 'smart_min_qty', 'smart_max_qty', 'smart_is_critical'], 'limit': 50})

print(f"Total storable products: {len(products)}")
print("\n=== HIỆN TẠI ===")
has_threshold = [p for p in products if p['smart_min_qty'] > 0 or p['smart_is_critical']]
no_threshold = [p for p in products if p['smart_min_qty'] == 0 and not p['smart_is_critical']]
print(f"✓ Có threshold: {len(has_threshold)}")
print(f"✗ Chưa có threshold: {len(no_threshold)}")

print("\n=== VÍ DỤ SẢN PHẨM CHƯA CHUẨN HÓA ===")
for p in no_threshold[:5]:
    print(f"  {p['default_code']:15} {p['name']:25} qty={p['qty_available']:6} min={p['smart_min_qty']} max={p['smart_max_qty']}")

print("\n=== THỐNG KÊ SẢN PHẨM CÓ THRESHOLD ===")
for p in has_threshold[:5]:
    print(f"  {p['default_code']:15} {p['name']:25} qty={p['qty_available']:6} min={p['smart_min_qty']:5} max={p['smart_max_qty']:5} crit={p['smart_is_critical']}")
