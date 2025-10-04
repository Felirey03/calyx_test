from odoo import models, fields, api

class AccountMove(models.Model):
    _inherit = 'account.move'

    sale_channel_id = fields.Many2one(
        'sales.channels',
        string='Canal de Venta'
    )

    @api.model
    def create(self, vals):
        if vals.get('invoice_origin'):
            sale_order = self.env['sale.order'].search([('name', '=', vals['invoice_origin'])], limit=1)
            if sale_order:
                vals['sale_channel_id'] = sale_order.sale_channel_id.id
                vals['journal_id'] = sale_order.sale_channel_id.journal_id.id or vals.get('journal_id')
        return super(AccountMove, self).create(vals)
