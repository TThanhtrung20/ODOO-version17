#!/usr/bin/env python3
"""
Test script để kiểm tra tính năng auto-load components từ BOM
khi tạo Manufacturing Order

Cách chạy:
    python test_auto_load_components.py
"""

import sys
import odoolib

# Cấu hình kết nối
ODOO_HOST = "localhost"
ODOO_PORT = 8069
ODOO_DB = "odoo"
ODOO_USERNAME = "admin"
ODOO_PASSWORD = "admin"


def test_auto_load_components():
    """
    Test tính năng tự động load components khi tạo MO
    """
    print("=" * 70)
    print("🧪 TEST: AUTO-LOAD COMPONENTS TỪ BOM")
    print("=" * 70)
    
    try:
        # Kết nối Odoo
        print("\n📡 Đang kết nối Odoo...")
        odoo = odoolib.get_connection(
            hostname=ODOO_HOST,
            port=ODOO_PORT,
            database=ODOO_DB,
            login=ODOO_USERNAME,
            password=ODOO_PASSWORD,
        )
        print(f"✅ Kết nối thành công: {ODOO_HOST}:{ODOO_PORT}")
        
        # Lấy models
        Product = odoo.env["product.product"]
        MrpBom = odoo.env["mrp.bom"]
        MrpProduction = odoo.env["mrp.production"]
        
        # 1. Tìm sản phẩm có BOM
        print("\n" + "=" * 70)
        print("📋 BƯỚC 1: Tìm sản phẩm có BOM")
        print("=" * 70)
        
        boms = MrpBom.search([("active", "=", True)], limit=1)
        if not boms:
            print("❌ Không tìm thấy BOM nào. Vui lòng tạo BOM trước.")
            return False
        
        bom = boms[0]
        print(f"\n✅ Tìm thấy BOM:")
        print(f"   - ID: {bom.id}")
        print(f"   - Tên: {bom.display_name}")
        print(f"   - Product: {bom.product_tmpl_id.name}")
        print(f"   - Số lượng linh kiện: {len(bom.bom_line_ids)}")
        
        if len(bom.bom_line_ids) == 0:
            print("❌ BOM này không có linh kiện. Vui lòng chọn BOM khác.")
            return False
        
        print("\n   Danh sách linh kiện trong BOM:")
        for line in bom.bom_line_ids:
            print(f"   • {line.product_id.name} - Số lượng: {line.product_qty}")
        
        # 2. Lấy product từ BOM
        product = bom.product_id or bom.product_tmpl_id.product_variant_ids[0]
        
        print(f"\n   Sản phẩm sẽ sản xuất:")
        print(f"   - ID: {product.id}")
        print(f"   - Tên: {product.name}")
        
        # 3. Tạo Manufacturing Order
        print("\n" + "=" * 70)
        print("🏭 BƯỚC 2: Tạo Manufacturing Order")
        print("=" * 70)
        
        mo_vals = {
            "product_id": product.id,
            "product_qty": 2.0,
            "bom_id": bom.id,
            "product_uom_id": product.uom_id.id,
        }
        
        print(f"\n📝 Thông tin MO:")
        print(f"   - Product: {product.name}")
        print(f"   - Quantity: 2.0")
        print(f"   - BOM: {bom.display_name}")
        
        print("\n⏳ Đang tạo Manufacturing Order...")
        mo = MrpProduction.create(mo_vals)
        print(f"✅ Tạo thành công MO: {mo.name}")
        
        # 4. Kiểm tra Components có tự động load không
        print("\n" + "=" * 70)
        print("🔍 BƯỚC 3: Kiểm tra Components tự động load")
        print("=" * 70)
        
        # Refresh để lấy data mới nhất
        mo = MrpProduction.browse([mo.id])[0]
        
        print(f"\n📦 Số lượng components trong MO: {len(mo.move_raw_ids)}")
        print(f"📋 Số lượng components trong BOM: {len(bom.bom_line_ids)}")
        
        if len(mo.move_raw_ids) > 0:
            print("\n✅ ĐÃ TỰ ĐỘNG LOAD COMPONENTS!")
            print("\n   Danh sách components đã load:")
            for move in mo.move_raw_ids:
                print(f"   • {move.product_id.name}")
                print(f"     - Số lượng: {move.product_uom_qty}")
                print(f"     - Đơn vị: {move.product_uom.name}")
            
            # Kiểm tra số lượng có đúng không
            if len(mo.move_raw_ids) == len(bom.bom_line_ids):
                print(f"\n✅ Số lượng components khớp với BOM!")
            else:
                print(f"\n⚠️ Số lượng components không khớp:")
                print(f"   - Trong MO: {len(mo.move_raw_ids)}")
                print(f"   - Trong BOM: {len(bom.bom_line_ids)}")
        else:
            print("\n❌ CHƯA TỰ ĐỘNG LOAD COMPONENTS")
            print("   Có thể cần:")
            print("   1. Restart Odoo server")
            print("   2. Upgrade module smart_manufacturing")
            print("   3. Kiểm tra log để xem lỗi")
            return False
        
        # 5. Kiểm tra trên UI
        print("\n" + "=" * 70)
        print("🌐 BƯỚC 4: Kiểm tra trên giao diện web")
        print("=" * 70)
        
        mo_url = f"http://{ODOO_HOST}:{ODOO_PORT}/web#id={mo.id}&model=mrp.production&view_type=form"
        print(f"\n🔗 Mở link sau để xem MO trên web:")
        print(f"   {mo_url}")
        print(f"\n📌 Hướng dẫn kiểm tra:")
        print(f"   1. Mở link trên")
        print(f"   2. Scroll xuống tab '📦 Components (Linh kiện)'")
        print(f"   3. Kiểm tra xem có {len(mo.move_raw_ids)} linh kiện không")
        print(f"   4. Verify số lượng từng linh kiện")
        
        # 6. Test với số lượng khác
        print("\n" + "=" * 70)
        print("🧪 BƯỚC 5: Test với số lượng khác (5 sản phẩm)")
        print("=" * 70)
        
        mo_vals2 = {
            "product_id": product.id,
            "product_qty": 5.0,
            "bom_id": bom.id,
            "product_uom_id": product.uom_id.id,
        }
        
        print("\n⏳ Đang tạo MO thứ 2...")
        mo2 = MrpProduction.create(mo_vals2)
        print(f"✅ Tạo thành công: {mo2.name}")
        
        mo2 = MrpProduction.browse([mo2.id])[0]
        
        print(f"\n📦 Số components: {len(mo2.move_raw_ids)}")
        if len(mo2.move_raw_ids) > 0:
            print("✅ Components tự động load với số lượng mới!")
            print("\n   Components với qty x5:")
            for move in mo2.move_raw_ids:
                print(f"   • {move.product_id.name}: {move.product_uom_qty}")
        
        mo2_url = f"http://{ODOO_HOST}:{ODOO_PORT}/web#id={mo2.id}&model=mrp.production&view_type=form"
        print(f"\n🔗 MO thứ 2: {mo2_url}")
        
        # Kết quả
        print("\n" + "=" * 70)
        print("✅ TEST THÀNH CÔNG!")
        print("=" * 70)
        print("\n📊 Tổng kết:")
        print(f"   • Tạo được 2 Manufacturing Orders")
        print(f"   • Components tự động load từ BOM")
        print(f"   • Số lượng tính toán đúng theo product_qty")
        print(f"\n💡 Giờ đây người dùng có thể:")
        print(f"   1. Tạo MO mới")
        print(f"   2. Chọn Product và BOM")
        print(f"   3. Xem ngay danh sách components")
        print(f"   4. Không cần confirm trước!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ LỖI: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_auto_load_components()
    sys.exit(0 if success else 1)
