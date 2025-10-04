from odoo import models, fields, api

class SalesChannels(models.Model):
    _name = 'sales.channels'
    _description = 'Sales Channels'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Nombre del Canal', required=True)
    code = fields.Char(string='Codigo',readonly=True)
    warehouse_id = fields.Many2one('stock.warehouse', string='Depósito')
    journal_id = fields.Many2one('account.journal', string='Diario de Factura')

    sale_order_ids = fields.One2many(
        'sale.order',       #Modelo destino
        'sale_channel_id',  #Campo Many2one en sale.order que lo relaciona
        string='Órdenes de Venta'
    )
    
    name = fields.Char(
        string='Nombre del Canal', 
        required=True, 
        tracking=True  
    )

    sale_channel_id = fields.Many2one(
        'sale.channel', 
        string='Canal de Venta',
        tracking=True  
    )

    warehouse_id = fields.Many2one(
        'stock.warehouse', 
        string='Almacén',
        tracking=True
    )

    @api.model
    def create(self, vals):
        if vals.get('code', 'Nuevo') == 'Nuevo':
            vals['code'] = self.env['ir.sequence'].next_by_code('sales.channels.code') or 'Nuevo'
        return super(SalesChannels, self).create(vals)

