#!/usr/bin/env python3
"""
Script tạo BOM (Bill of Materials) chuẩn Odoo MRP
để test tính năng auto-load components

Cách chạy:
    python create_mrp_bom.py
"""

import sys
import odoolib

# Cấu hình kết nối
ODOO_HOST = "localhost"
ODOO_PORT = 8069
ODOO_DB = "odoo"
ODOO_USERNAME = "admin"
ODOO_PASSWORD = "admin"


def create_sample_products_and_bom():
    """
    Tạo sản phẩm mẫu và BOM để test
    """
    print("=" * 70)
    print("🏭 TẠO SẢN PHẨM VÀ BOM MẪU CHO ODOO MRP")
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
        ProductTemplate = odoo.env["product.template"]
        MrpBom = odoo.env["mrp.bom"]
        MrpBomLine = odoo.env["mrp.bom.line"]
        ProductCategory = odoo.env["product.category"]
        ProductUom = odoo.env["uom.uom"]
        
        # 1. Tạo category
        print("\n" + "=" * 70)
        print("📁 BƯỚC 1: Tạo Product Category")
        print("=" * 70)
        
        category_ids = ProductCategory.search([("name", "=", "Nhà vệ sinh di động")])
        if category_ids:
            category_id = category_ids[0]
            print(f"✅ Category đã tồn tại: ID {category_id}")
        else:
            category_id = ProductCategory.create({
                "name": "Nhà vệ sinh di động",
                "parent_id": False,
            })
            print(f"✅ Tạo category mới: ID {category_id}")
        
        # 2. Tạo các linh kiện (components)
        print("\n" + "=" * 70)
        print("🔩 BƯỚC 2: Tạo các linh kiện")
        print("=" * 70)
        
        components = [
            {"name": "Cửa nhà vệ sinh", "price": 500000, "code": "DOOR-WC-01"},
            {"name": "Bồn cầu", "price": 800000, "code": "TOILET-01"},
            {"name": "Bồn nước", "price": 300000, "code": "TANK-01"},
            {"name": "Bồn rửa tay", "price": 250000, "code": "SINK-01"},
            {"name": "Khung sắt chính", "price": 1200000, "code": "FRAME-01"},
            {"name": "Panel tường", "price": 400000, "code": "PANEL-01"},
            {"name": "Ống nước Φ20", "price": 15000, "code": "PIPE-20"},
            {"name": "Van nước", "price": 50000, "code": "VALVE-01"},
        ]
        
        component_products = {}
        uom_unit = ProductUom.search([("name", "=", "Units")], limit=1)[0]
        
        for comp in components:
            # Check xem đã tồn tại chưa
            existing = Product.search([("default_code", "=", comp["code"])])
            if existing:
                product_id = existing[0]
                print(f"✅ {comp['name']} đã tồn tại (ID: {product_id})")
            else:
                # Tạo product template
                template_vals = {
                    "name": comp["name"],
                    "type": "product",
                    "categ_id": category_id,
                    "list_price": comp["price"],
                    "standard_price": comp["price"] * 0.7,  # Cost price
                    "uom_id": uom_unit,
                    "uom_po_id": uom_unit,
                    "purchase_ok": True,
                    "sale_ok": False,  # Component không bán lẻ
                    "default_code": comp["code"],
                }
                
                template_id = ProductTemplate.create(template_vals)
                
                # Lấy product variant
                template = ProductTemplate.browse([template_id])[0]
                product_id = template.product_variant_ids[0] if template.product_variant_ids else None
                
                print(f"✅ Tạo {comp['name']} (ID: {product_id})")
            
            component_products[comp["code"]] = product_id
        
        # 3. Tạo sản phẩm thành phẩm
        print("\n" + "=" * 70)
        print("🏠 BƯỚC 3: Tạo sản phẩm thành phẩm")
        print("=" * 70)
        
        final_product_code = "WC-MOBILE-BASIC"
        existing_product = Product.search([("default_code", "=", final_product_code)])
        
        if existing_product:
            final_product_id = existing_product[0]
            final_product = Product.browse([final_product_id])[0]
            print(f"✅ Sản phẩm đã tồn tại: {final_product.name} (ID: {final_product_id})")
        else:
            template_vals = {
                "name": "Nhà vệ sinh di động - Cơ bản",
                "type": "product",
                "categ_id": category_id,
                "list_price": 20000000,  # 20 triệu
                "standard_price": 15000000,  # 15 triệu (cost)
                "uom_id": uom_unit,
                "uom_po_id": uom_unit,
                "purchase_ok": False,
                "sale_ok": True,
                "default_code": final_product_code,
            }
            
            template_id = ProductTemplate.create(template_vals)
            template = ProductTemplate.browse([template_id])[0]
            final_product_id = template.product_variant_ids[0]
            final_product = Product.browse([final_product_id])[0]
            
            print(f"✅ Tạo sản phẩm: {final_product.name} (ID: {final_product_id})")
        
        # 4. Tạo BOM
        print("\n" + "=" * 70)
        print("📋 BƯỚC 4: Tạo BOM (Bill of Materials)")
        print("=" * 70)
        
        # Check xem đã có BOM chưa
        existing_bom = MrpBom.search([
            ("product_tmpl_id", "=", final_product.product_tmpl_id.id),
            ("product_id", "=", final_product_id)
        ])
        
        if existing_bom:
            bom_id = existing_bom[0]
            bom = MrpBom.browse([bom_id])[0]
            print(f"✅ BOM đã tồn tại: {bom.display_name} (ID: {bom_id})")
            print(f"   Có {len(bom.bom_line_ids)} linh kiện")
        else:
            # Tạo BOM mới
            bom_vals = {
                "product_tmpl_id": final_product.product_tmpl_id.id,
                "product_id": final_product_id,
                "product_qty": 1.0,
                "product_uom_id": uom_unit,
                "type": "normal",  # Normal BOM (not Kit)
                "code": f"BOM-{final_product_code}",
            }
            
            bom_id = MrpBom.create(bom_vals)
            print(f"✅ Tạo BOM: ID {bom_id}")
            
            # 5. Thêm BOM lines (components)
            print("\n" + "=" * 70)
            print("🔧 BƯỚC 5: Thêm linh kiện vào BOM")
            print("=" * 70)
            
            bom_lines_data = [
                {"code": "DOOR-WC-01", "qty": 1.0},
                {"code": "TOILET-01", "qty": 1.0},
                {"code": "TANK-01", "qty": 1.0},
                {"code": "SINK-01", "qty": 1.0},
                {"code": "FRAME-01", "qty": 2.0},  # 2 khung
                {"code": "PANEL-01", "qty": 4.0},  # 4 panel
                {"code": "PIPE-20", "qty": 5.0},   # 5 mét ống
                {"code": "VALVE-01", "qty": 2.0},  # 2 van
            ]
            
            for line_data in bom_lines_data:
                comp_id = component_products.get(line_data["code"])
                if not comp_id:
                    print(f"⚠️ Không tìm thấy component: {line_data['code']}")
                    continue
                
                comp_product = Product.browse([comp_id])[0]
                
                line_vals = {
                    "bom_id": bom_id,
                    "product_id": comp_id,
                    "product_qty": line_data["qty"],
                    "product_uom_id": uom_unit,
                }
                
                line_id = MrpBomLine.create(line_vals)
                print(f"   ✅ {comp_product.name}: {line_data['qty']} cái")
            
            bom = MrpBom.browse([bom_id])[0]
            print(f"\n✅ BOM hoàn tất với {len(bom.bom_line_ids)} linh kiện")
        
        # 6. Tóm tắt
        print("\n" + "=" * 70)
        print("📊 TÓM TẮT")
        print("=" * 70)
        
        print(f"\n✅ Sản phẩm: {final_product.name}")
        print(f"   - ID: {final_product_id}")
        print(f"   - Code: {final_product.default_code}")
        print(f"   - Giá bán: {final_product.list_price:,.0f} VND")
        
        print(f"\n✅ BOM: {bom.display_name}")
        print(f"   - ID: {bom_id}")
        print(f"   - Code: {bom.code}")
        print(f"   - Số linh kiện: {len(bom.bom_line_ids)}")
        
        print(f"\n📋 Chi tiết BOM:")
        for line in bom.bom_line_ids:
            line_obj = MrpBomLine.browse([line])[0]
            print(f"   • {line_obj.product_id.name}: {line_obj.product_qty} {line_obj.product_uom_id.name}")
        
        # 7. Test ngay
        print("\n" + "=" * 70)
        print("🧪 BƯỚC 6: Test tạo Manufacturing Order")
        print("=" * 70)
        
        MrpProduction = odoo.env["mrp.production"]
        
        mo_vals = {
            "product_id": final_product_id,
            "product_qty": 2.0,
            "bom_id": bom_id,
            "product_uom_id": uom_unit,
        }
        
        print(f"\n⏳ Đang tạo Manufacturing Order để test...")
        mo_id = MrpProduction.create(mo_vals)
        print(f"✅ Tạo thành công MO: {mo_id}")
        
        # Refresh để lấy data mới
        mo = MrpProduction.browse([mo_id])[0]
        
        print(f"\n📦 Components đã load:")
        print(f"   - Số lượng: {len(mo.move_raw_ids)}")
        
        if len(mo.move_raw_ids) > 0:
            print(f"   ✅ TỰ ĐỘNG LOAD COMPONENTS THÀNH CÔNG!")
            print(f"\n   Chi tiết:")
            for move in mo.move_raw_ids:
                print(f"   • {move.product_id.name}: {move.product_uom_qty}")
        else:
            print(f"   ⚠️ Chưa có components. Cần upgrade module smart_manufacturing")
        
        # URL để xem
        mo_url = f"http://{ODOO_HOST}:{ODOO_PORT}/web#id={mo_id}&model=mrp.production&view_type=form"
        print(f"\n🔗 Xem Manufacturing Order:")
        print(f"   {mo_url}")
        
        bom_url = f"http://{ODOO_HOST}:{ODOO_PORT}/web#id={bom_id}&model=mrp.bom&view_type=form"
        print(f"\n🔗 Xem BOM:")
        print(f"   {bom_url}")
        
        print("\n" + "=" * 70)
        print("✅ HOÀN TẤT!")
        print("=" * 70)
        print("\n📋 Bước tiếp theo:")
        print("   1. Upgrade module smart_manufacturing lên v1.0.2")
        print("   2. Tạo MO mới và test")
        print("   3. Components sẽ tự động hiện!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ LỖI: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = create_sample_products_and_bom()
    sys.exit(0 if success else 1)
