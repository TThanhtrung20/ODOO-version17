#!/usr/bin/env python3
"""
Script tạo TẤT CẢ BOM cho các sản phẩm nhà vệ sinh

Tạo BOM cho:
1. Nhà vệ sinh di động đơn - Cơ bản (NVSDDD-CB)
2. Nhà vệ sinh di động đơn - Cao cấp (NVSDDD-CC)
3. Xe kéo chở nhà vệ sinh (XK-NVSDDD)

Cách chạy:
    python create_all_boms.py
"""

import sys
import odoorpc

# Cấu hình kết nối
ODOO_HOST = "localhost"
ODOO_PORT = 8069
ODOO_DB = "odoo_tutorial"
ODOO_USERNAME = "admin@example.com"
ODOO_PASSWORD = "admin123"


def create_all_boms():
    """
    Tạo tất cả BOM cho các sản phẩm
    """
    print("=" * 80)
    print("🏭 TẠO TẤT CẢ BOM CHO SẢN PHẨM NHÀ VỆ SINH")
    print("=" * 80)
    
    try:
        # Kết nối Odoo
        print("\n📡 Đang kết nối Odoo...")
        odoo = odoorpc.ODOO(ODOO_HOST, port=ODOO_PORT)
        odoo.login(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD)
        print(f"✅ Kết nối thành công: {ODOO_HOST}:{ODOO_PORT}")
        
        # Lấy models
        Product = odoo.env["product.product"]
        ProductTemplate = odoo.env["product.template"]
        MrpBom = odoo.env["mrp.bom"]
        MrpBomLine = odoo.env["mrp.bom.line"]
        ProductCategory = odoo.env["product.category"]
        ProductUom = odoo.env["uom.uom"]
        
        # Lấy UOM (Unit of Measure)
        ProductUom = odoo.env["uom.uom"]
        
        # Thử tìm các tên đơn vị phổ biến
        uom_unit = None
        for uom_name in ["Units", "Unit(s)", "Unit", "Cái", "Chiếc"]:
            uom_ids = ProductUom.search([("name", "=", uom_name)], limit=1)
            if uom_ids:
                uom_unit = uom_ids[0]
                print(f"✅ Tìm thấy đơn vị đo: {uom_name} (ID: {uom_unit})")
                break
        
        # Nếu không tìm thấy, lấy đơn vị đầu tiên
        if not uom_unit:
            uom_ids = ProductUom.search([], limit=1)
            if uom_ids:
                uom_unit = uom_ids[0]
                uom_obj = ProductUom.browse([uom_unit])[0]
                print(f"⚠️ Không tìm thấy 'Units', dùng: {uom_obj.name} (ID: {uom_unit})")
            else:
                print("❌ Không tìm thấy đơn vị đo nào!")
                return False
        
        # 1. Tạo/lấy category
        print("\n" + "=" * 80)
        print("📁 BƯỚC 1: Tạo Product Category")
        print("=" * 80)
        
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
        
        # 2. Tạo các linh kiện chung
        print("\n" + "=" * 80)
        print("🔩 BƯỚC 2: Tạo các linh kiện")
        print("=" * 80)
        
        # Lấy company_id
        Company = odoo.env["res.company"]
        company_ids = Company.search([], limit=1)
        if company_ids:
            company_id = company_ids[0]
            company = Company.browse([company_id])[0]
            print(f"✅ Company: {company.name} (ID: {company_id})")
        else:
            print("❌ Không tìm thấy company!")
            return False
        
        components_data = {
            # Linh kiện cơ bản
            "DOOR-WC-01": {"name": "Cửa nhà vệ sinh", "price": 500000},
            "TOILET-01": {"name": "Bồn cầu", "price": 800000},
            "TOILET-02": {"name": "Bồn cầu cao cấp", "price": 1200000},
            "TANK-01": {"name": "Bồn nước", "price": 300000},
            "TANK-02": {"name": "Bồn nước lớn", "price": 450000},
            "SINK-01": {"name": "Bồn rửa tay", "price": 250000},
            "SINK-02": {"name": "Bồn rửa tay inox", "price": 400000},
            "FRAME-01": {"name": "Khung sắt chính", "price": 1200000},
            "FRAME-02": {"name": "Khung sắt cao cấp", "price": 1800000},
            "PANEL-01": {"name": "Panel tường", "price": 400000},
            "PANEL-02": {"name": "Panel tường cách nhiệt", "price": 600000},
            "PIPE-20": {"name": "Ống nước Φ20", "price": 15000},
            "PIPE-25": {"name": "Ống nước Φ25", "price": 20000},
            "VALVE-01": {"name": "Van nước", "price": 50000},
            "VALVE-02": {"name": "Van nước inox", "price": 80000},
            "LIGHT-01": {"name": "Đèn LED", "price": 100000},
            "FAN-01": {"name": "Quạt thông gió", "price": 200000},
            "MIRROR-01": {"name": "Gương soi", "price": 150000},
            
            # Linh kiện xe kéo
            "WHEEL-01": {"name": "Bánh xe", "price": 800000},
            "AXLE-01": {"name": "Trục xe", "price": 1500000},
            "HITCH-01": {"name": "Móc kéo", "price": 500000},
            "BRAKE-01": {"name": "Hệ thống phanh", "price": 1200000},
            "CHASSIS-01": {"name": "Khung gầm xe", "price": 3000000},
        }
        
        component_products = {}
        
        for code, comp in components_data.items():
            # Check xem đã tồn tại chưa
            existing = Product.search([("default_code", "=", code)])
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
                    "standard_price": comp["price"] * 0.7,
                    "uom_id": uom_unit,
                    "uom_po_id": uom_unit,
                    "purchase_ok": True,
                    "sale_ok": False,
                    "default_code": code,
                    "company_id": company_id,  # Thêm company_id
                }
                
                template_id = ProductTemplate.create(template_vals)
                template = ProductTemplate.browse([template_id])[0]
                product_id = template.product_variant_ids[0].id if template.product_variant_ids else None
                
                print(f"✅ Tạo {comp['name']} (ID: {product_id})")
            
            component_products[code] = product_id
        
        # 3. Định nghĩa các sản phẩm và BOM tương ứng
        print("\n" + "=" * 80)
        print("🏠 BƯỚC 3: Tạo BOM cho các sản phẩm")
        print("=" * 80)
        
        products_boms = [
            {
                "code": "NVSDDD-CB",
                "name": "Nhà vệ sinh di động đơn - Phiên bản cơ bản",
                "price": 25000000,
                "cost": 18000000,
                "components": [
                    ("DOOR-WC-01", 1.0),
                    ("TOILET-01", 1.0),
                    ("TANK-01", 1.0),
                    ("SINK-01", 1.0),
                    ("FRAME-01", 2.0),
                    ("PANEL-01", 4.0),
                    ("PIPE-20", 5.0),
                    ("VALVE-01", 2.0),
                ],
            },
            {
                "code": "NVSDDD-CC",
                "name": "Nhà vệ sinh di động đơn - Phiên bản cao cấp",
                "price": 35000000,
                "cost": 26000000,
                "components": [
                    ("DOOR-WC-01", 1.0),
                    ("TOILET-02", 1.0),  # Bồn cầu cao cấp
                    ("TANK-02", 1.0),    # Bồn nước lớn
                    ("SINK-02", 1.0),    # Bồn rửa inox
                    ("FRAME-02", 2.0),   # Khung cao cấp
                    ("PANEL-02", 4.0),   # Panel cách nhiệt
                    ("PIPE-25", 6.0),    # Ống lớn hơn
                    ("VALVE-02", 2.0),   # Van inox
                    ("LIGHT-01", 2.0),   # Đèn LED
                    ("FAN-01", 1.0),     # Quạt
                    ("MIRROR-01", 1.0),  # Gương
                ],
            },
            {
                "code": "XK-NVSDDD",
                "name": "Xe kéo chở nhà vệ sinh",
                "price": 45000000,
                "cost": 35000000,
                "components": [
                    ("WHEEL-01", 4.0),      # 4 bánh
                    ("AXLE-01", 2.0),       # 2 trục
                    ("HITCH-01", 1.0),      # Móc kéo
                    ("BRAKE-01", 1.0),      # Phanh
                    ("CHASSIS-01", 1.0),    # Khung gầm
                    ("FRAME-01", 4.0),      # Khung sắt
                    ("PANEL-01", 2.0),      # Panel bảo vệ
                ],
            },
        ]
        
        created_boms = []
        
        for prod_data in products_boms:
            print(f"\n{'=' * 80}")
            print(f"📦 Xử lý: {prod_data['name']}")
            print("=" * 80)
            
            # Tìm hoặc tạo sản phẩm
            existing_product = Product.search([("default_code", "=", prod_data["code"])])
            
            if existing_product:
                final_product_id = existing_product[0]
                final_product = Product.browse([final_product_id])[0]
                print(f"✅ Sản phẩm đã tồn tại: {final_product.name} (ID: {final_product_id})")
            else:
                template_vals = {
                    "name": prod_data["name"],
                    "type": "product",
                    "categ_id": category_id,
                    "list_price": prod_data["price"],
                    "standard_price": prod_data["cost"],
                    "uom_id": uom_unit,
                    "uom_po_id": uom_unit,
                    "purchase_ok": False,
                    "sale_ok": True,
                    "default_code": prod_data["code"],
                    "company_id": company_id,  # Thêm company_id
                }
                
                template_id = ProductTemplate.create(template_vals)
                template = ProductTemplate.browse([template_id])[0]
                final_product_id = template.product_variant_ids[0].id
                final_product = Product.browse([final_product_id])[0]
                
                print(f"✅ Tạo sản phẩm: {final_product.name} (ID: {final_product_id})")
            
            # Tạo BOM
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
                    "type": "normal",
                    "code": f"BOM-{prod_data['code']}",
                }
                
                bom_id = MrpBom.create(bom_vals)
                print(f"✅ Tạo BOM: ID {bom_id}")
                
                # Thêm BOM lines
                print(f"   📋 Thêm {len(prod_data['components'])} linh kiện:")
                
                for comp_code, qty in prod_data["components"]:
                    comp_id = component_products.get(comp_code)
                    if not comp_id:
                        print(f"   ⚠️ Không tìm thấy component: {comp_code}")
                        continue
                    
                    comp_product = Product.browse([comp_id])[0]
                    
                    line_vals = {
                        "bom_id": bom_id,
                        "product_id": comp_id,
                        "product_qty": qty,
                        "product_uom_id": uom_unit,
                    }
                    
                    line_id = MrpBomLine.create(line_vals)
                    print(f"      ✅ {comp_product.name}: {qty} cái")
                
                bom = MrpBom.browse([bom_id])[0]
                print(f"   ✅ BOM hoàn tất với {len(bom.bom_line_ids)} linh kiện")
            
            created_boms.append({
                "product": final_product,
                "product_id": final_product_id,
                "bom": bom,
                "bom_id": bom_id,
            })
        
        # 4. Tóm tắt
        print("\n" + "=" * 80)
        print("📊 TÓM TẮT")
        print("=" * 80)
        
        print(f"\n✅ Đã tạo/kiểm tra {len(created_boms)} BOM:")
        
        for item in created_boms:
            print(f"\n📦 {item['product'].name}")
            print(f"   Product ID: {item['product_id']}")
            print(f"   Code: {item['product'].default_code}")
            print(f"   Giá bán: {item['product'].list_price:,.0f} VND")
            print(f"   BOM ID: {item['bom_id']}")
            print(f"   Số linh kiện: {len(item['bom'].bom_line_ids)}")
            
            bom_url = f"http://{ODOO_HOST}:{ODOO_PORT}/web#id={item['bom_id']}&model=mrp.bom&view_type=form"
            print(f"   🔗 Xem BOM: {bom_url}")
        
        # 5. Test tạo MO
        print("\n" + "=" * 80)
        print("🧪 BƯỚC 4: Test tạo Manufacturing Order")
        print("=" * 80)
        
        MrpProduction = odoo.env["mrp.production"]
        
        # Test với sản phẩm đầu tiên
        test_item = created_boms[0]
        
        mo_vals = {
            "product_id": test_item['product_id'],
            "product_qty": 2.0,
            "bom_id": test_item['bom_id'],
            "product_uom_id": uom_unit,
        }
        
        print(f"\n⏳ Đang tạo MO test cho: {test_item['product'].name}")
        mo_id = MrpProduction.create(mo_vals)
        mo = MrpProduction.browse([mo_id])[0]
        
        print(f"✅ Tạo thành công MO: {mo.name} (ID: {mo_id})")
        print(f"\n📦 Components đã load: {len(mo.move_raw_ids)}")
        
        if len(mo.move_raw_ids) > 0:
            print(f"   ✅ TỰ ĐỘNG LOAD COMPONENTS THÀNH CÔNG!")
            print(f"\n   Chi tiết:")
            for move in mo.move_raw_ids:
                print(f"   • {move.product_id.name}: {move.product_uom_qty}")
        else:
            print(f"   ⚠️ Chưa có components. Cần upgrade module smart_manufacturing lên v1.0.2")
        
        mo_url = f"http://{ODOO_HOST}:{ODOO_PORT}/web#id={mo_id}&model=mrp.production&view_type=form"
        print(f"\n🔗 Xem Manufacturing Order: {mo_url}")
        
        print("\n" + "=" * 80)
        print("✅ HOÀN TẤT!")
        print("=" * 80)
        
        print(f"\n📋 Tổng số:")
        print(f"   • Linh kiện: {len(component_products)}")
        print(f"   • Sản phẩm: {len(created_boms)}")
        print(f"   • BOM: {len(created_boms)}")
        
        print(f"\n🎯 Bước tiếp theo:")
        print(f"   1. Upgrade module smart_manufacturing lên v1.0.2")
        print(f"   2. Tạo MO mới và test")
        print(f"   3. Components sẽ tự động hiện!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ LỖI: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = create_all_boms()
    sys.exit(0 if success else 1)
