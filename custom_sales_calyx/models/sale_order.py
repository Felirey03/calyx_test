from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    sale_channel_id = fields.Many2one(
        'sales.channels',   
        string='Canal de Venta',
    )

    credit_status = fields.Selection(
        [
            ('no_limit', 'Sin límite de crédito'),
            ('available', 'Crédito disponible'),
            ('blocked', 'Crédito bloqueado')
        ],
        string='Crédito',
        compute='_compute_credit_status',
        store=True,
        readonly=True
    )

    @api.depends('partner_id', 'order_line')
    def _compute_credit_status(self):
        for order in self:
            order.credit_status = 'no_limit'  #valor por defecto

            partner = order.partner_id
            sale_channel = getattr(order, 'sale_channel_id', False)  #si tienes canal de venta

            #buscar grupo de credito del partner para el canal
            credit_groups = partner.credit_group_ids.filtered(lambda g: g.sale_channel_id == sale_channel)

            if credit_groups:
                total_credit_available = sum(g.credit_available for g in credit_groups)
                if order.amount_total > total_credit_available:
                    order.credit_status = 'blocked'
                else:
                    order.credit_status = 'available'
                    
                    
                    
    @api.onchange('partner_id', 'sale_channel_id', 'order_line')
    def _onchange_credit_status(self):
        """Para que el color y valor se actualicen en la vista al cambiar cliente, canal o lineas"""
        self._compute_credit_status()            

    @api.constrains('credit_status')
    def _check_credit_blocked(self):
        """No permitir confirmar venta si credito bloqueado"""
        for order in self:
            if order.credit_status == 'blocked':
                raise ValidationError(
                    "No se puede confirmar la venta porque el credito del cliente esta bloqueado."
                )


    @api.onchange('sale_channel_id')
    def _onchange_sale_channel_id(self):
        if self.sale_channel_id and self.sale_channel_id.warehouse_id:
            self.warehouse_id = self.sale_channel_id.warehouse_id

    def _prepare_invoice(self):
        invoice_vals = super()._prepare_invoice()
        if self.sale_channel_id and self.sale_channel_id.journal_id:
            invoice_vals['journal_id'] = self.sale_channel_id.journal_id.id
        if self.sale_channel_id:
            invoice_vals['sale_channel_id'] = self.sale_channel_id.id
        return invoice_vals