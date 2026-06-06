#!/usr/bin/env python3
"""
Script test chức năng đặt lệnh sản xuất (Manufacturing Order)
Test tạo lệnh sản xuất sản phẩm và xuất linh kiện
"""
import odoorpc
import os
from datetime import datetime

# ===== CẤU HÌNH ODOO =====
ODOO_HOST = os.getenv("ODOO_HOST", "localhost")
ODOO_PORT = int(os.getenv("ODOO_PORT", "8069"))
ODOO_DB = os.getenv("ODOO_DB", "odoo17")
ODOO_USER = os.getenv("ODOO_USER", "admin")
ODOO_PASSWORD = os.getenv("ODOO_PASSWORD", "admin")

def connect_odoo():
    """Kết nối Odoo"""
    print(f"🔌 Đang kết nối Odoo: {ODOO_HOST}:{ODOO_PORT} DB={ODOO_DB}")
    odoo = odoorpc.ODOO(ODOO_HOST, port=ODOO_PORT)
    odoo.login(ODOO_DB, ODOO_USER, ODOO_PASSWORD)
    print(f"✓ Đã kết nối Odoo - User: {ODOO_USER}\n")
    return odoo

def test_product_bom(odoo):
    """Test 1: Kiểm tra sản phẩm và BOM"""
    print("=" * 60)
    print("TEST 1: KIỂM TRA SẢN PHẨM VÀ BOM")
    print("=" * 60)
    
    Product = odoo.env['product.product']
    ComponentLine = odoo.env['smart.product.component.line']
    
    # Tìm sản phẩm đã tạo
    products = Product.search([
        ('name', 'ilike', 'Nhà vệ sinh'),
        ('active', '=', True)
    ])
    
    if not products:
        print("❌ Không tìm thấy sản phẩm nào!")
        return None
    
    print(f"\n📦 Tìm thấy {len(products)} sản phẩm:\n")
    
    for prod_id in products[:3]:  # Chỉ hiển thị 3 sản phẩm đầu
        product = Product.browse(prod_id)
        
        # Lấy BOM (danh sách linh kiện)
        bom_lines = ComponentLine.search([('product_id', '=', prod_id)])
        
        print(f"   ID: {product.id}")
        print(f"   Tên: {product.name}")
        print(f"   Giá: {product.list_price:,.0f} VND")
        print(f"   Tồn kho: {product.qty_available}")
        print(f"   Số linh kiện trong BOM: {len(bom_lines)}")
        
        if bom_lines:
            print(f"   📋 Chi tiết BOM:")
            for line_id in bom_lines[:5]:  # Hiển thị 5 linh kiện đầu
                line = ComponentLine.browse(line_id)
                Component = odoo.env['smart.component']
                comp = Component.browse(line.component_id)
                print(f"      - {comp.name}: {line.quantity} {comp.uom_id.name}")
        print()
    
    # Chọn sản phẩm đầu tiên để test
    selected_product = Product.browse(products[0])
    print(f"✓ Chọn sản phẩm để test: {selected_product.name}\n")
    
    return selected_product

def test_create_manufacturing_order(odoo, product, quantity=1):
    """Test 2: Tạo lệnh sản xuất (Manufacturing Order)"""
    print("=" * 60)
    print("TEST 2: TẠO LỆNH SẢN XUẤT (MANUFACTURING ORDER)")
    print("=" * 60)
    
    MrpProduction = odoo.env['mrp.production']
    PickingType = odoo.env['stock.picking.type']
    
    # Tìm picking type cho sản xuất
    picking_types = PickingType.search([
        ('code', '=', 'mrp_operation'),
        ('company_id', '=', odoo.env.user.company_id.id)
    ], limit=1)
    
    if not picking_types:
        print("❌ Không tìm thấy picking type cho sản xuất!")
        return None
    
    picking_type = PickingType.browse(picking_types[0])
    
    print(f"\n📝 Tạo lệnh sản xuất:")
    print(f"   Sản phẩm: {product.name}")
    print(f"   Số lượng: {quantity}")
    print(f"   Picking Type: {picking_type.name}")
    
    # Tạo Manufacturing Order
    try:
        mo_data = {
            'product_id': product.id,
            'product_qty': quantity,
            'product_uom_id': product.uom_id.id,
            'picking_type_id': picking_type.id,
            'company_id': odoo.env.user.company_id.id,
        }
        
        mo_id = MrpProduction.create(mo_data)
        mo = MrpProduction.browse(mo_id)
        
        print(f"\n✓ Đã tạo Manufacturing Order:")
        print(f"   ID: {mo.id}")
        print(f"   Tên: {mo.name}")
        print(f"   Trạng thái: {mo.state}")
        print(f"   Sản phẩm: {mo.product_id.name}")
        print(f"   Số lượng: {mo.product_qty} {mo.product_uom_id.name}")
        
        return mo
        
    except Exception as e:
        print(f"❌ Lỗi khi tạo Manufacturing Order: {e}")
        return None

def test_component_issue(odoo, mo):
    """Test 3: Tạo phiếu xuất linh kiện cho lệnh sản xuất"""
    print("\n" + "=" * 60)
    print("TEST 3: TẠO PHIẾU XUẤT LINH KIỆN")
    print("=" * 60)
    
    ComponentIssue = odoo.env['smart.component.issue']
    
    try:
        print(f"\n📋 Tạo phiếu xuất linh kiện cho MO: {mo.name}")
        
        # Tạo Component Issue từ Manufacturing Order
        issue_data = {
            'production_id': mo.id,
            'issue_type': 'production',
            'product_id': mo.product_id.id,
            'product_tmpl_id': mo.product_tmpl_id.id,
            'origin': mo.name,
        }
        
        issue_id = ComponentIssue.create(issue_data)
        issue = ComponentIssue.browse(issue_id)
        
        # Trigger onchange để load linh kiện từ BOM
        issue._onchange_production_id()
        
        print(f"\n✓ Đã tạo phiếu xuất linh kiện:")
        print(f"   ID: {issue.id}")
        print(f"   Tên: {issue.name}")
        print(f"   Trạng thái: {issue.state}")
        print(f"   Loại: {issue.issue_type}")
        print(f"   Manufacturing Order: {issue.production_reference}")
        
        # Hiển thị danh sách linh kiện cần xuất
        if issue.line_ids:
            print(f"\n   📦 Danh sách linh kiện cần xuất ({len(issue.line_ids)} items):")
            
            Component = odoo.env['smart.component']
            for line_id in issue.line_ids[:10]:  # Hiển thị 10 linh kiện đầu
                IssueLine = odoo.env['smart.component.issue.line']
                line = IssueLine.browse(line_id)
                comp = Component.browse(line.component_id)
                
                print(f"      - {comp.name}")
                print(f"        Số lượng cần: {line.quantity} {comp.uom_id.name}")
                print(f"        Tồn kho: {comp.qty_on_hand} {comp.uom_id.name}")
                
                if comp.qty_on_hand < line.quantity:
                    print(f"        ⚠️  THIẾU: {line.quantity - comp.qty_on_hand} {comp.uom_id.name}")
        else:
            print("\n   ⚠️  Không có linh kiện nào trong phiếu xuất!")
            print("   Lý do có thể:")
            print("   - Sản phẩm chưa có BOM (Bill of Materials)")
            print("   - BOM chưa được cấu hình đúng")
        
        return issue
        
    except Exception as e:
        print(f"❌ Lỗi khi tạo phiếu xuất linh kiện: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_check_stock_availability(odoo, issue):
    """Test 4: Kiểm tra tồn kho và đề xuất mua hàng"""
    print("\n" + "=" * 60)
    print("TEST 4: KIỂM TRA TỒN KHO VÀ ĐỀ XUẤT")
    print("=" * 60)
    
    if not issue or not issue.line_ids:
        print("⚠️  Không có phiếu xuất linh kiện để kiểm tra")
        return
    
    Component = odoo.env['smart.component']
    IssueLine = odoo.env['smart.component.issue.line']
    
    shortage_list = []
    sufficient_list = []
    
    print("\n📊 Phân tích tồn kho:\n")
    
    for line_id in issue.line_ids:
        line = IssueLine.browse(line_id)
        comp = Component.browse(line.component_id)
        
        needed = line.quantity
        available = comp.qty_on_hand
        shortage = needed - available
        
        if shortage > 0:
            shortage_list.append({
                'component': comp.name,
                'needed': needed,
                'available': available,
                'shortage': shortage,
                'uom': comp.uom_id.name,
                'cost': comp.standard_price,
            })
        else:
            sufficient_list.append(comp.name)
    
    # Hiển thị kết quả
    print(f"✓ Đủ linh kiện: {len(sufficient_list)}/{len(issue.line_ids)}")
    print(f"⚠️  Thiếu linh kiện: {len(shortage_list)}/{len(issue.line_ids)}")
    
    if shortage_list:
        print(f"\n❌ DANH SÁCH LINH KIỆN THIẾU:\n")
        total_cost = 0
        
        for idx, item in enumerate(shortage_list, 1):
            cost = item['shortage'] * item['cost']
            total_cost += cost
            
            print(f"{idx}. {item['component']}")
            print(f"   Cần: {item['needed']} {item['uom']}")
            print(f"   Có: {item['available']} {item['uom']}")
            print(f"   Thiếu: {item['shortage']} {item['uom']}")
            print(f"   Giá: {item['cost']:,.0f} VND/{item['uom']}")
            print(f"   Tổng tiền cần mua: {cost:,.0f} VND")
            print()
        
        print(f"💰 TỔNG CHI PHÍ MUA LINH KIỆN THIẾU: {total_cost:,.0f} VND\n")
        
        # Đề xuất
        print("💡 ĐỀ XUẤT:")
        print("   1. Tạo Purchase Request để mua linh kiện thiếu")
        print("   2. Hoặc điều chuyển từ kho khác (nếu có)")
        print("   3. Hoặc giảm số lượng sản xuất")
    else:
        print("\n✅ TẤT CẢ LINH KIỆN ĐỀU ĐỦ! Có thể bắt đầu sản xuất.\n")

def test_confirm_production_order(odoo, mo):
    """Test 5: Xác nhận lệnh sản xuất"""
    print("\n" + "=" * 60)
    print("TEST 5: XÁC NHẬN LỆNH SẢN XUẤT")
    print("=" * 60)
    
    MrpProduction = odoo.env['mrp.production']
    
    try:
        print(f"\n📋 Xác nhận Manufacturing Order: {mo.name}")
        print(f"   Trạng thái hiện tại: {mo.state}")
        
        if mo.state == 'draft':
            # Confirm Manufacturing Order
            mo.action_confirm()
            
            # Reload để lấy trạng thái mới
            mo = MrpProduction.browse(mo.id)
            
            print(f"   ✓ Đã xác nhận!")
            print(f"   Trạng thái mới: {mo.state}")
            
            # Hiển thị thông tin work orders nếu có
            if hasattr(mo, 'workorder_ids') and mo.workorder_ids:
                print(f"   📋 Work Orders: {len(mo.workorder_ids)}")
        else:
            print(f"   ℹ️  Đã ở trạng thái: {mo.state}")
        
        return True
        
    except Exception as e:
        print(f"❌ Lỗi khi xác nhận MO: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test function"""
    print("\n" + "=" * 70)
    print(" " * 15 + "TEST CHỨC NĂNG ĐẶT LỆNH SẢN XUẤT")
    print("=" * 70)
    print()
    
    try:
        # Kết nối Odoo
        odoo = connect_odoo()
        
        # Test 1: Kiểm tra sản phẩm và BOM
        product = test_product_bom(odoo)
        if not product:
            print("\n❌ Không thể tiếp tục test - không có sản phẩm!")
            return
        
        # Test 2: Tạo Manufacturing Order
        quantity = 2  # Sản xuất 2 sản phẩm
        mo = test_create_manufacturing_order(odoo, product, quantity)
        if not mo:
            print("\n❌ Không thể tạo Manufacturing Order!")
            return
        
        # Test 3: Tạo phiếu xuất linh kiện
        issue = test_component_issue(odoo, mo)
        
        # Test 4: Kiểm tra tồn kho
        test_check_stock_availability(odoo, issue)
        
        # Test 5: Xác nhận lệnh sản xuất
        test_confirm_production_order(odoo, mo)
        
        # Tổng kết
        print("\n" + "=" * 70)
        print("TỔNG KẾT TEST")
        print("=" * 70)
        print(f"\n✅ Test hoàn thành!")
        print(f"\n📝 Kết quả:")
        print(f"   - Manufacturing Order ID: {mo.id}")
        print(f"   - Tên: {mo.name}")
        print(f"   - Sản phẩm: {product.name}")
        print(f"   - Số lượng: {quantity}")
        if issue:
            print(f"   - Component Issue ID: {issue.id}")
            print(f"   - Tên phiếu xuất: {issue.name}")
            print(f"   - Số linh kiện: {len(issue.line_ids)}")
        
        print(f"\n🔗 Truy cập Odoo để xem chi tiết:")
        print(f"   http://{ODOO_HOST}:{ODOO_PORT}/web#id={mo.id}&model=mrp.production&view_type=form")
        
    except Exception as e:
        print(f"\n❌ LỖI: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 70)
    input("\nNhấn Enter để thoát...")

if __name__ == "__main__":
    main()
