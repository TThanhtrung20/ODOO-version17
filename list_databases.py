#!/usr/bin/env python3
"""
Script liệt kê tất cả databases trong Odoo
"""

import odoorpc

ODOO_HOST = "localhost"
ODOO_PORT = 8069

try:
    print("🔍 Đang tìm databases...")
    odoo = odoorpc.ODOO(ODOO_HOST, port=ODOO_PORT)
    
    # List all databases
    databases = odoo.db.list()
    
    print(f"\n✅ Tìm thấy {len(databases)} database(s):")
    for i, db in enumerate(databases, 1):
        print(f"   {i}. {db}")
    
    print(f"\n📝 Sửa file create_all_boms.py:")
    print(f"   Dòng 20: ODOO_DB = \"{databases[0]}\"")
    
except Exception as e:
    print(f"\n❌ LỖI: {e}")
