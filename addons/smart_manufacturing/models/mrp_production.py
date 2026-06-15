from odoo import api, fields, models


class MrpProduction(models.Model):
    _inherit = "mrp.production"

    @api.onchange("product_id", "product_qty", "bom_id")
    def _onchange_product_id_auto_load_components(self):
        """
        Tự động load components từ BOM khi:
        - Chọn product
        - Thay đổi số lượng
        - Chọn BOM khác
        
        Điều này giúp người dùng thấy ngay danh sách linh kiện cần dùng
        mà không cần phải confirm Manufacturing Order trước
        """
        if not self.product_id or not self.bom_id:
            return
        
        # Clear existing move_raw_ids nếu đang ở draft
        if self.state in ['draft', 'confirmed']:
            self.move_raw_ids = [(5, 0, 0)]
            
            # Load components từ BOM
            bom = self.bom_id
            if bom:
                factor = self.product_uom_id._compute_quantity(
                    self.product_qty, bom.product_uom_id
                ) / bom.product_qty
                
                boms, lines = bom.explode(self.product_id, factor, picking_type=self.bom_id.picking_type_id)
                
                # Tạo move_raw_ids từ BOM lines
                move_vals_list = []
                for bom_line, line_data in lines:
                    move_vals_list.append(
                        self._get_move_raw_values(
                            bom_line.product_id,
                            line_data['qty'],
                            bom_line.product_uom_id
                        )
                    )
                
                if move_vals_list:
                    self.move_raw_ids = [(0, 0, vals) for vals in move_vals_list]

    def _get_move_raw_values(self, product_id, product_qty, product_uom):
        """
        Tạo values cho stock.move (component line)
        """
        self.ensure_one()
        
        # Lấy location, nếu chưa có thì dùng default
        source_location = self.location_src_id
        if not source_location:
            # Lấy location mặc định từ picking_type hoặc warehouse
            if self.picking_type_id and self.picking_type_id.default_location_src_id:
                source_location = self.picking_type_id.default_location_src_id
            else:
                # Fallback: lấy stock location của company
                source_location = self.env['stock.location'].search([
                    ('usage', '=', 'internal'),
                    ('company_id', '=', self.company_id.id)
                ], limit=1)
        
        # Lấy destination location (production location)
        dest_location = self.product_id.with_company(self.company_id).property_stock_production
        if not dest_location:
            dest_location = self.env.ref('stock.location_production', raise_if_not_found=False)
        
        data = {
            'name': self.name or '/',
            'date': self.date_planned_start or fields.Datetime.now(),
            'date_deadline': self.date_deadline or False,
            'product_id': product_id.id,
            'product_uom': product_uom.id,
            'product_uom_qty': product_qty,
            'location_id': source_location.id if source_location else False,
            'location_dest_id': dest_location.id if dest_location else False,
            'raw_material_production_id': self.id,
            'company_id': self.company_id.id,
            'operation_id': False,
            'price_unit': product_id.standard_price,
            'procure_method': 'make_to_stock',
            'origin': self.name or '/',
            'state': 'draft',
            'group_id': self.procurement_group_id.id if self.procurement_group_id else False,
        }
        return data

    @api.model_create_multi
    def create(self, vals_list):
        """
        Override create để tự động load components ngay khi tạo MO mới
        """
        productions = super().create(vals_list)
        
        # Tự động load components cho các MO mới tạo
        for production in productions:
            if production.state == 'draft' and production.product_id and production.bom_id:
                if not production.move_raw_ids:
                    production._onchange_product_id_auto_load_components()
        
        return productions
