#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script import linh kiện (components) từ Excel vào Odoo Smart Inventory
"""
import xmlrpc.client
import openpyxl
import os

# Cấu hình Odoo
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_tutorial"
ODOO_USERNAME = "admin@example.com"
ODOO_PASSWORD = "admin123"

# Đường dẫn files
BASE_PATH = r"c:\Users\TRUNG PC\OneDrive\Máy tính\demo"

FILES_CONFIG = {
    "Dien.xlsx": {
        "category": "Điện",
        "start_row": 8,  # Dựa vào dimensions A7:M77, data bắt đầu từ row 8
    },
    "Khung nha.xlsx": {
        "category": "Khung nhà",
        "start_row": 2,
    },
    "khung xe.xlsx": {
        "category": "Khung xe",
        "start_row": 2,
    },
    "Nuoc.xlsx": {
        "category": "Nước",
        "start_row": 2,
    },
    "Nội  thất.xlsx": {
        "category": "Nội thất",
        "start_row": 2,
    },
    "Phu kien.xlsx": {
        "category": "Phụ kiện",
        "start_row": 2,
    },
}

# Cột trong Excel (0-indexed)
COL_STT = 0
COL_NAME = 1
COL_DINH_MUC = 2
COL_DVT = 3
COL_DON_GIA = 4
COL_NCC = 10
COL_LIEN_HE = 11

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
    """Lấy hoặc tạo category"""
    category_ids = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'smart.component.category', 'search',
        [[['name', '=', category_name]]]
    )
    
    if category_ids:
        print(f"   📁 Category '{category_name}' exists (ID: {category_ids[0]})")
        return category_ids[0]
    
    # Tạo mới
    category_id = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'smart.component.category', 'create',
        [{'name': category_name}]
    )
    print(f"   📁 Created category '{category_name}' (ID: {category_id})")
    return category_id

def get_or_create_vendor(models, uid, vendor_name, phone=None):
    """Lấy hoặc tạo vendor (res.partner)"""
    if not vendor_name or vendor_name == "None":
        return None
        
    vendor_ids = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'res.partner', 'search',
        [[['name', '=', vendor_name], ['supplier_rank', '>', 0]]]
    )
    
    if vendor_ids:
        return vendor_ids[0]
    
    # Tạo mới vendor
    vendor_data = {
        'name': vendor_name,
        'supplier_rank': 1,
        'is_company': True,
    }
    if phone:
        vendor_data['phone'] = str(phone)
    
    vendor_id = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'res.partner', 'create',
        [vendor_data]
    )
    print(f"      🏢 Created vendor '{vendor_name}' (ID: {vendor_id})")
    return vendor_id

def clean_value(val):
    """Clean giá trị từ Excel"""
    if val is None or val == "None":
        return None
    return str(val).strip() if isinstance(val, str) else val

def import_file(models, uid, filename, config):
    """Import một file Excel"""
    filepath = os.path.join(BASE_PATH, filename)
    
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filename}")
        return 0, 0
    
    print(f"\n{'='*60}")
    print(f"📄 Processing: {filename}")
    print(f"{'='*60}")
    
    # Lấy/tạo category
    category_id = get_or_create_category(models, uid, config['category'])
    
    # Đọc Excel
    wb = openpyxl.load_workbook(filepath, data_only=True)
    ws = wb.active
    
    created_count = 0
    updated_count = 0
    error_count = 0
    
    for row_idx, row in enumerate(ws.iter_rows(min_row=config['start_row'], values_only=True), config['start_row']):
        # Lấy tên sản phẩm
        name = clean_value(row[COL_NAME])
        
        if not name:
            continue
            
        print(f"\n   Row {row_idx}: {name}")
        
        try:
            # Chuẩn bị dữ liệu component
            component_data = {
                'name': name,
                'category_id': category_id,
                'use_unit_tracking': False,  # Không theo dõi theo mã đơn vị
            }
            
            # Đơn vị tính
            if row[COL_DVT]:
                component_data['uom'] = clean_value(row[COL_DVT])
            
            # Đơn giá (standard_price trong model)
            if row[COL_DON_GIA]:
                try:
                    component_data['standard_price'] = float(row[COL_DON_GIA])
                except:
                    pass
            
            # Thêm note với thông tin vendor (vì model không có vendor_id trực tiếp)
            vendor_name = clean_value(row[COL_NCC])
            phone = clean_value(row[COL_LIEN_HE])
            if vendor_name or phone:
                notes = []
                if vendor_name:
                    notes.append(f"NCC: {vendor_name}")
                if phone:
                    notes.append(f"Liên hệ: {phone}")
                component_data['note'] = " | ".join(notes)
            
            # Kiểm tra xem component đã tồn tại chưa (theo tên + category)
            existing_ids = models.execute_kw(
                ODOO_DB, uid, ODOO_PASSWORD,
                'smart.component', 'search',
                [[['name', '=', name], ['category_id', '=', category_id]]]
            )
            
            if existing_ids:
                # Update
                models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'smart.component', 'write',
                    [existing_ids, component_data]
                )
                print(f"      ✏️  Updated component ID: {existing_ids[0]}")
                updated_count += 1
            else:
                # Create
                component_id = models.execute_kw(
                    ODOO_DB, uid, ODOO_PASSWORD,
                    'smart.component', 'create',
                    [component_data]
                )
                print(f"      ✅ Created component ID: {component_id}")
                created_count += 1
                
        except Exception as e:
            print(f"      ❌ Error: {e}")
            error_count += 1
    
    print(f"\n📊 Summary for {filename}:")
    print(f"   ✅ Created: {created_count}")
    print(f"   ✏️  Updated: {updated_count}")
    print(f"   ❌ Errors: {error_count}")
    
    return created_count, updated_count

def main():
    print("\n" + "="*60)
    print("🚀 ODOO COMPONENT IMPORT TOOL")
    print("="*60)
    
    try:
        # Kết nối Odoo
        uid, models = connect_odoo()
        
        total_created = 0
        total_updated = 0
        
        # Import từng file
        for filename, config in FILES_CONFIG.items():
            created, updated = import_file(models, uid, filename, config)
            total_created += created
            total_updated += updated
        
        # Tổng kết
        print("\n" + "="*60)
        print("🎉 IMPORT COMPLETED!")
        print("="*60)
        print(f"Total Created: {total_created}")
        print(f"Total Updated: {total_updated}")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
