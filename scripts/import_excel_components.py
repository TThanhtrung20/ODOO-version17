#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script import linh kiện từ Excel vào Odoo Smart Inventory
Đọc các file Excel và import vào smart.component
"""

import xmlrpc.client
import openpyxl
import os
from pathlib import Path

# ===== CẤU HÌNH ODOO =====
ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_tutorial"
ODOO_USERNAME = "admin@example.com"
ODOO_PASSWORD = "admin123"

# ===== ĐƯỜNG DẪN FILE EXCEL =====
BASE_PATH = Path(r"c:\Users\TRUNG PC\OneDrive\Máy tính\demo")
EXCEL_FILES = {
    "Phụ kiện": BASE_PATH / "Phu kien.xlsx",
    "Nước": BASE_PATH / "Nuoc.xlsx",
    "Nội thất": BASE_PATH / "Nội  thất.xlsx",
    "Điện": BASE_PATH / "Dien.xlsx",
    "Khung xe": BASE_PATH / "khung xe.xlsx",
    "Khung nhà": BASE_PATH / "Khung nha.xlsx",
}

# ===== KẾT NỐI ODOO =====
def connect_odoo():
    """Kết nối Odoo qua XML-RPC"""
    try:
        common = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/common')
        uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})
        
        if not uid:
            print("❌ Đăng nhập thất bại! Kiểm tra username/password")
            return None, None, None
        
        models = xmlrpc.client.ServerProxy(f'{ODOO_URL}/xmlrpc/2/object')
        print(f"✅ Kết nối Odoo thành công! User ID: {uid}")
        return common, uid, models
    
    except Exception as e:
        print(f"❌ Lỗi kết nối Odoo: {e}")
        return None, None, None


# ===== TẠO HOẶC TÌM DANH MỤC =====
def get_or_create_category(models, uid, category_name):
    """Tạo hoặc lấy ID danh mục linh kiện"""
    try:
        # Tìm danh mục đã tồn tại
        category_ids = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'smart.component.category', 'search',
            [[['name', '=', category_name]]]
        )
        
        if category_ids:
            print(f"  📁 Danh mục '{category_name}' đã tồn tại (ID: {category_ids[0]})")
            return category_ids[0]
        
        # Tạo danh mục mới
        category_id = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'smart.component.category', 'create',
            [{'name': category_name}]
        )
        print(f"  ✅ Tạo danh mục '{category_name}' thành công (ID: {category_id})")
        return category_id
    
    except Exception as e:
        print(f"  ❌ Lỗi tạo danh mục '{category_name}': {e}")
        return None


# ===== LẤY KHO MẶC ĐỊNH =====
def get_default_warehouse(models, uid):
    """Lấy kho mặc định (WH/Stock)"""
    try:
        warehouse_ids = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'stock.warehouse', 'search',
            [[['code', '=', 'WH']]]
        )
        
        if warehouse_ids:
            return warehouse_ids[0]
        
        # Nếu không có WH, lấy kho đầu tiên
        warehouse_ids = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'stock.warehouse', 'search',
            [[]]
        )
        return warehouse_ids[0] if warehouse_ids else None
    
    except Exception as e:
        print(f"❌ Lỗi lấy kho: {e}")
        return None


# ===== ĐỌC FILE EXCEL =====
def read_excel_file(file_path):
    """Đọc file Excel và trả về danh sách linh kiện"""
    try:
        wb = openpyxl.load_workbook(file_path, data_only=True)
        ws = wb.active
        
        components = []
        
        # Đọc từ dòng 3 (bỏ qua header)
        for row in ws.iter_rows(min_row=3, values_only=True):
            if not row[1]:  # Bỏ qua dòng trống (cột tên linh kiện)
                continue
            
            # Lấy dữ liệu từ các cột
            stt = row[0]
            name = str(row[1]).strip() if row[1] else ""
            unit = str(row[2]).strip() if row[2] else "Cái"
            don_gia_von = row[4] if row[4] else 0
            don_gia_ban = row[5] if row[5] else 0
            so_luong = row[6] if row[6] else 0
            
            if not name:
                continue
            
            components.append({
                'name': name,
                'code': f"AUTO-{stt}" if stt else "",
                'unit': unit,
                'cost': float(don_gia_von) if don_gia_von else 0,
                'price': float(don_gia_ban) if don_gia_ban else 0,
                'qty': float(so_luong) if so_luong else 0,
            })
        
        return components
    
    except Exception as e:
        print(f"❌ Lỗi đọc file {file_path}: {e}")
        return []


# ===== TẠO LINH KIỆN =====
def create_component(models, uid, component_data, category_id, warehouse_id):
    """Tạo linh kiện trong Odoo"""
    try:
        # Kiểm tra linh kiện đã tồn tại chưa
        existing_ids = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'smart.component', 'search',
            [[['name', '=', component_data['name']]]]
        )
        
        if existing_ids:
            print(f"    ⚠️ Linh kiện '{component_data['name']}' đã tồn tại, bỏ qua")
            return existing_ids[0]
        
        # Tạo linh kiện mới
        vals = {
            'name': component_data['name'],
            'code': component_data['code'],
            'category_id': category_id,
            'warehouse_id': warehouse_id,
            'track_by_unit': False,  # Không theo dõi serial
        }
        
        component_id = models.execute_kw(
            ODOO_DB, uid, ODOO_PASSWORD,
            'smart.component', 'create',
            [vals]
        )
        
        print(f"    ✅ Tạo '{component_data['name']}' (ID: {component_id})")
        return component_id
    
    except Exception as e:
        print(f"    ❌ Lỗi tạo linh kiện '{component_data['name']}': {e}")
        return None


# ===== MAIN =====
def main():
    print("=" * 80)
    print("🚀 SCRIPT IMPORT LINH KIỆN TỪ EXCEL VÀO ODOO")
    print("=" * 80)
    
    # Kết nối Odoo
    common, uid, models = connect_odoo()
    if not uid:
        return
    
    # Lấy kho mặc định
    warehouse_id = get_default_warehouse(models, uid)
    if not warehouse_id:
        print("❌ Không tìm thấy kho, dừng import")
        return
    
    print(f"📦 Sử dụng kho ID: {warehouse_id}")
    print()
    
    # Import từng file
    total_created = 0
    total_skipped = 0
    
    for category_name, file_path in EXCEL_FILES.items():
        print(f"📂 Xử lý file: {category_name} ({file_path.name})")
        
        if not file_path.exists():
            print(f"  ⚠️ File không tồn tại, bỏ qua")
            continue
        
        # Tạo/lấy danh mục
        category_id = get_or_create_category(models, uid, category_name)
        if not category_id:
            continue
        
        # Đọc file Excel
        components = read_excel_file(file_path)
        print(f"  📊 Đọc được {len(components)} linh kiện")
        
        # Tạo từng linh kiện
        for comp in components:
            result = create_component(models, uid, comp, category_id, warehouse_id)
            if result:
                total_created += 1
            else:
                total_skipped += 1
        
        print()
    
    # Báo cáo
    print("=" * 80)
    print("✅ HOÀN TẤT IMPORT!")
    print(f"📊 Tổng kết:")
    print(f"  - Tạo mới: {total_created} linh kiện")
    print(f"  - Bỏ qua: {total_skipped} linh kiện")
    print("=" * 80)


if __name__ == "__main__":
    main()
