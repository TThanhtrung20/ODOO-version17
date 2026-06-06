#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tạo sản phẩm mẫu trong Odoo với BOM linh kiện
"""
import xmlrpc.client

# Cấu hình Odoo
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_tutorial"
ODOO_USERNAME = "admin@example.com"
ODOO_PASSWORD = "admin123"

def connect_odoo():
    """Kết nối Odoo"""
    print(f"🔗 Connecting to Odoo at {ODOO_URL}...")
    common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
    uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})
    
    if not uid:
        raise Exception("❌ Authentication failed!")
    
    print(f"✅ Connected! User ID: {uid}")
    models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
    return uid, models

def get_or_create_category(models, uid, category_name):
    """Lấy hoặc tạo category sản phẩm"""
    category_ids = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'product.category', 'search',
        [[['name', '=', category_name]]]
    )
    
    if category_ids:
        return category_ids[0]
    
    # Tạo mới
    category_id = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'product.category', 'create',
        [{'name': category_name}]
    )
    print(f"   📁 Created category '{category_name}' (ID: {category_id})")
    return category_id

def get_component_by_name(models, uid, component_name):
    """Tìm linh kiện theo tên"""
    component_ids = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'smart.component', 'search',
        [[['name', '=', component_name]]],
        {'limit': 1}
    )
    return component_ids[0] if component_ids else None

def get_company_id(models, uid):
    """Lấy company ID"""
    company_ids = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'res.company', 'search',
        [[]],
        {'limit': 1}
    )
    return company_ids[0] if company_ids else None

def create_product_with_bom(models, uid, product_data, bom_components):
    """Tạo sản phẩm với BOM linh kiện"""
    
    # 1. Tạo product template
    print(f"\n📦 Creating product: {product_data['name']}")
    
    company_id = get_company_id(models, uid)
    
    template_vals = {
        'name': product_data['name'],
        'type': 'product',  # Storable product
        'list_price': product_data.get('list_price', 0),
        'standard_price': product_data.get('standard_price', 0),
        'categ_id': product_data.get('categ_id'),
        'sale_ok': True,
        'purchase_ok': False,
        'company_id': company_id,
    }
    
    if product_data.get('default_code'):
        template_vals['default_code'] = product_data['default_code']
    
    template_id = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'product.template', 'create',
        [template_vals]
    )
    
    print(f"   ✅ Created product template ID: {template_id}")
    
    # 2. Lấy product.product (variant) tự động tạo ra
    product_ids = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'product.product', 'search',
        [[['product_tmpl_id', '=', template_id]]]
    )
    
    if not product_ids:
        print(f"   ❌ Product variant not found!")
        return None
    
    product_id = product_ids[0]
    print(f"   ✅ Product variant ID: {product_id}")
    
    # 3. Thêm BOM linh kiện (smart.product.component.line)
    if bom_components:
        print(f"   📋 Adding {len(bom_components)} components to BOM:")
        
        for comp_name, quantity in bom_components:
            component_id = get_component_by_name(models, uid, comp_name)
            
            if not component_id:
                print(f"      ⚠️  Component '{comp_name}' not found - skipping")
                continue
            
            # Tạo BOM line
            bom_line_vals = {
                'product_tmpl_id': template_id,
                'component_id': component_id,
                'quantity': quantity,
            }
            
            bom_line_id = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'smart.product.component.line', 'create',
                [bom_line_vals]
            )
            
            print(f"      ✅ {comp_name}: {quantity}")
    
    return template_id

def main():
    print("\n" + "="*60)
    print("🏭 TẠO SẢN PHẨM MẪU VỚI BOM LINH KIỆN")
    print("="*60)
    
    try:
        uid, models = connect_odoo()
        
        # Tạo category
        category_id = get_or_create_category(models, uid, "Nhà vệ sinh di động")
        
        # Danh sách sản phẩm mẫu
        products = [
            {
                'name': 'Nhà vệ sinh di động đơn - Phiên bản cơ bản',
                'default_code': 'NVSDDD-CB',
                'list_price': 25000000,  # 25 triệu
                'standard_price': 18000000,  # 18 triệu (giá vốn)
                'categ_id': category_id,
                'bom': [
                    ('Ống Ø20', 50),
                    ('Ống Ø25', 30),
                    ('Van Ø20', 5),
                    ('Co Ø20', 10),
                    ('Tê Ø20', 8),
                    ('Dây điện 1.5 cadivi trắng', 50),
                    ('Dây điện 1.5 cadivi đen', 30),
                    ('Ống điện Ø20', 20),
                    ('MCB 2 cực 16A Sino', 2),
                    ('Đèn led siêu mỏng DC 12V 6W Trắng ấm 3000K', 2),
                    ('Thép hộp mạ kẽm HP 50*100*2mm', 15),
                    ('Thép vuông mạ kẽm HP 50*50*1.4mm', 20),
                    ('Bồn cầu', 1),
                    ('Lavabo con hưu góc phải', 1),
                    ('Vòi nhấn lavabo', 1),
                    ('Bệ Tiểu Nam - U0221-PW', 1),
                ]
            },
            {
                'name': 'Nhà vệ sinh di động đơn - Phiên bản cao cấp',
                'default_code': 'NVSDDD-CC',
                'list_price': 35000000,  # 35 triệu
                'standard_price': 26000000,  # 26 triệu
                'categ_id': category_id,
                'bom': [
                    ('Ống Ø20', 60),
                    ('Ống Ø25', 40),
                    ('Van Ø20', 8),
                    ('Co Ø20', 15),
                    ('Tê Ø20', 12),
                    ('Dây điện 4.0 Cadivi đen', 40),
                    ('Dây điện 1.5 cadivi trắng', 60),
                    ('Ống điện Ø20', 30),
                    ('MCB 2 cực 32A Sino', 2),
                    ('Đèn led siêu mỏng DC 12V 6W Trắng ấm 3000K', 4),
                    ('Quạt hút 12V', 2),
                    ('Thép hộp mạ kẽm HP 50*100*2mm', 20),
                    ('Thép vuông mạ kẽm HP 50*50*1.4mm', 25),
                    ('Alu Trắng ngoài trời - EV3002 : 3mm*0.21 nhôm', 3),
                    ('Bồn cầu', 1),
                    ('Lavabo con hưu góc phải', 1),
                    ('Vòi nhấn lavabo', 1),
                    ('Bệ Tiểu Nam - U0221-PW', 1),
                    ('Gương led', 1),
                    ('Máy lạnh', 1),
                ]
            },
            {
                'name': 'Xe kéo chở nhà vệ sinh',
                'default_code': 'XK-NVSDDD',
                'list_price': 45000000,  # 45 triệu
                'standard_price': 35000000,  # 35 triệu
                'categ_id': category_id,
                'bom': [
                    ('Thép vuông đen HP 75*75*3mm', 30),
                    ('Thép hộp đen 25*50*3mm', 25),
                    ('Thép tấm 1200*560*2mm', 4),
                    ('Lốp DRC 5.50R13 14PR D725 TL', 4),
                    ('Mâm 13 6 lỗ KIA 300 ( Mâm dùng cho lốp 5.50R13 )', 4),
                    ('Trục bánh xe', 2),
                    ('Nhíp xe APM', 2),
                    ('Bộ đầu kéo xe', 1),
                    ('Dây điện 4.0 Cadivi đen', 50),
                    ('Dây điện 1.5 cadivi trắng', 80),
                    ('MCB 2 cực 32A Sino', 3),
                    ('Đèn Tín Hiệu Siêu Sáng Gắn Đuôi Xe Tải / Ô Tô', 4),
                    ('Đèn soi biển số', 2),
                ]
            },
        ]
        
        created_count = 0
        for product_data in products:
            bom = product_data.pop('bom', [])
            template_id = create_product_with_bom(models, uid, product_data, bom)
            if template_id:
                created_count += 1
        
        print("\n" + "="*60)
        print(f"🎉 HOÀN TẤT! Đã tạo {created_count}/{len(products)} sản phẩm")
        print("="*60)
        print("\n💡 Truy cập:")
        print("   → Inventory → Products → Products")
        print("   → URL: http://localhost:8069/web#model=product.product")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
