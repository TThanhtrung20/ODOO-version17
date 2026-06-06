#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script import TẤT CẢ linh kiện từ file "TỒN KHO 07.02.2026.xlsx"
- Nếu linh kiện đã có: cập nhật tồn kho
- Nếu linh kiện chưa có: tạo mới + set tồn kho
"""
import xmlrpc.client
import openpyxl
import os

# Cấu hình Odoo
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_tutorial"
ODOO_USERNAME = "admin@example.com"
ODOO_PASSWORD = "admin123"

# Đường dẫn file
FILE_PATH = r"c:\Users\TRUNG PC\OneDrive\Máy tính\demo\TỒN KHO 07.02.2026.xlsx"

# Cột trong Excel
COL_NAME = 0  # Cột A: Tên NVL
COL_UNIT = 1  # Cột B: Đơn vị
COL_TON = 5   # Cột F: Tồn kho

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

def get_or_create_category(models, uid, category_name="Linh kiện khác"):
    """Lấy hoặc tạo category"""
    category_ids = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'smart.component.category', 'search',
        [[['name', '=', category_name]]]
    )
    
    if category_ids:
        return category_ids[0]
    
    # Tạo mới
    category_id = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'smart.component.category', 'create',
        [{'name': category_name}]
    )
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

def create_component(models, uid, name, uom, qty, category_id):
    """Tạo linh kiện mới"""
    component_data = {
        'name': name,
        'uom': uom or 'pcs',
        'qty_on_hand': qty,
        'category_id': category_id,
        'use_unit_tracking': False,
    }
    
    component_id = models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'smart.component', 'create',
        [component_data]
    )
    return component_id

def update_component_stock(models, uid, component_id, qty):
    """Cập nhật tồn kho linh kiện"""
    models.execute_kw(
        ODOO_DB, uid, ODOO_PASSWORD,
        'smart.component', 'write',
        [[component_id], {'qty_on_hand': qty}]
    )

def clean_value(val):
    """Clean giá trị từ Excel"""
    if val is None or val == "None":
        return None
    if isinstance(val, str):
        val = val.strip()
        if val.startswith('='):
            return None
    return val

def parse_quantity(val):
    """Parse số lượng từ Excel"""
    if val is None or val == '' or val == 'None':
        return 0
    
    if isinstance(val, str) and val.startswith('='):
        return 0
    
    try:
        return float(val)
    except:
        return 0

def main():
    print("\n" + "="*80)
    print("📦 IMPORT TẤT CẢ LINH KIỆN TỪ FILE TỒN KHO")
    print("="*80)
    
    if not os.path.exists(FILE_PATH):
        print(f"❌ File not found: {FILE_PATH}")
        return
    
    try:
        # Kết nối Odoo
        uid, models = connect_odoo()
        
        # Lấy category mặc định
        category_id = get_or_create_category(models, uid, "Linh kiện từ tồn kho")
        print(f"   📁 Category ID: {category_id}")
        
        # Đọc Excel
        print(f"\n📄 Reading Excel file: {os.path.basename(FILE_PATH)}")
        wb = openpyxl.load_workbook(FILE_PATH, data_only=True)
        ws = wb.active
        
        created_count = 0
        updated_count = 0
        zero_count = 0
        error_count = 0
        
        # Bỏ qua 2 dòng header
        start_row = 3
        
        print(f"\n🔄 Processing rows from {start_row}...")
        print("-" * 80)
        
        for row_idx, row in enumerate(ws.iter_rows(min_row=start_row, values_only=True), start_row):
            # Lấy tên linh kiện
            name = clean_value(row[COL_NAME])
            
            if not name:
                continue
            
            # Lấy đơn vị
            uom = clean_value(row[COL_UNIT])
            
            # Lấy số lượng tồn
            qty = parse_quantity(row[COL_TON])
            
            # Bỏ qua nếu số lượng = 0
            if qty == 0:
                zero_count += 1
                continue
            
            try:
                # Tìm linh kiện trong Odoo
                component_id = get_component_by_name(models, uid, name)
                
                if component_id:
                    # Cập nhật tồn kho
                    update_component_stock(models, uid, component_id, qty)
                    print(f"Row {row_idx}: ✏️  '{name}' → Cập nhật tồn: {qty}")
                    updated_count += 1
                else:
                    # Tạo mới
                    component_id = create_component(models, uid, name, uom, qty, category_id)
                    print(f"Row {row_idx}: ✅ '{name}' → Tạo mới, tồn: {qty}")
                    created_count += 1
                
            except Exception as e:
                print(f"Row {row_idx}: ❌ '{name}' - Error: {e}")
                error_count += 1
        
        # Tổng kết
        print("\n" + "="*80)
        print("📊 KẾT QUẢ IMPORT")
        print("="*80)
        print(f"✅ Tạo mới: {created_count} linh kiện")
        print(f"✏️  Cập nhật: {updated_count} linh kiện")
        print(f"⊘  Tồn = 0 (bỏ qua): {zero_count} dòng")
        if error_count > 0:
            print(f"❌ Lỗi: {error_count} dòng")
        print(f"\n📈 TỔNG: {created_count + updated_count} linh kiện có tồn kho")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ Fatal Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
