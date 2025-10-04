from odoo import models

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    def _prepare_procurement_values(self, group_id=False):
        """Pasa el canal de venta a los pickings creados"""
        vals = super()._prepare_procurement_values(group_id)
        if self.order_id.sale_channel_id:
            vals['sale_channel_id'] = self.order_id.sale_channel_id.id
        return vals
