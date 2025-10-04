from odoo import models, fields, api
from odoo.exceptions import ValidationError

class CreditGroup(models.Model):
    _name = 'credit.group'
    _description = 'Credit Groups'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    #Nombre y codigo del grupo
    name = fields.Char(string='Nombre del Grupo', required=True)
    code = fields.Char(string='Codigo',readonly=True)


    #Canal de venta asociado
    sale_channel_id = fields.Many2one(
        'sales.channels',   
        string='Canal de Venta',
    )

    #Credito global, moneda fija de la compañia actual
    currency_id = fields.Many2one(
        'res.currency', string='Moneda',
        default=lambda self: self.env.company.currency_id,
        readonly=True
        )
    global_credit = fields.Monetary(string='Credito Global', 
        currency_field='currency_id', 
        required=True
        )


    #Credito utilizado (calculado)
    credit_used = fields.Monetary(
        string='Crédito Utilizado',
        currency_field='currency_id',
        compute='_compute_credit_used',
        store=False,
        readonly=True
    )

    #Credito disponible = global_credit - credit_used
    credit_available = fields.Monetary(
        string='Crédito Disponible',
        currency_field='currency_id',
        compute='_compute_credit_available',
        store=False,
        readonly=True
    )



    partner_ids = fields.Many2many(
        'res.partner',
        'credit_group_res_partner_rel',  # tabla relacional
        'credit_group_id',               # columna de credit.group
        'partner_id',                    # columna de res.partner
        string='Clientes del Grupo'
    )
    
    @api.model
    def create(self, vals):
        # Generar codigo automatico si no viene
        if not vals.get('code'):
            vals['code'] = self.env['ir.sequence'].next_by_code('credit.group.code') or 'New'

        #Validar que no contenga '026'
        if '026' in vals['code']:
            raise ValidationError("El código del grupo no puede contener la secuencia '026'.")

        return super(CreditGroup, self).create(vals)

    @api.depends('partner_ids')
    def _compute_credit_used(self):
        for group in self:
            total_used = 0.0
            partners = group.partner_ids

            if partners:
                #ordenes de venta confirmadas
                sale_orders = self.env['sale.order'].search([
                    ('partner_id', 'in', partners.ids),
                    ('state', 'in', ['sale', 'done'])
                ])
                for order in sale_orders:
                    #calcular total de las lineas
                    total_lines = sum(line.price_total for line in order.order_line)

                    #monto facturado
                    invoiced_amount = sum(order.invoice_ids.filtered(lambda inv: inv.state != 'cancel').mapped('amount_total'))

                    pending_amount = total_lines - invoiced_amount

                    if pending_amount > 0:
                        total_used += order.currency_id._convert(
                            pending_amount,
                            group.currency_id,
                            order.company_id,
                            fields.Date.today()
                        )

                invoices = self.env['account.move'].search([
                    ('partner_id', 'in', partners.ids),
                    ('move_type', '=', 'out_invoice'),
                    ('state', '=', 'posted'),
                    ('payment_state', '!=', 'paid')
                ])
                for inv in invoices:
                    if inv.amount_residual > 0:
                        total_used += inv.currency_id._convert(
                            inv.amount_residual,
                            group.currency_id,
                            inv.company_id,
                            fields.Date.today()
                        )

            group.credit_used = total_used
    
    @api.depends('global_credit', 'credit_used')
    def _compute_credit_available(self):
        for group in self:
            group.credit_available = group.global_credit - group.credit_used
            
    def get_credit_report_data(self):
        report_data = []
        for group in self:
            clientes = []
            for partner in group.partner_ids:
                sale_orders = self.env['sale.order'].search([
                    ('partner_id', '=', partner.id),
                    ('state', 'in', ['sale','done'])
                ])
                invoices = self.env['account.move'].search([
                    ('partner_id', '=', partner.id),
                    ('move_type', '=', 'out_invoice'),
                    ('state', 'in', ['posted','open'])
                ])
                clientes.append({
                    'name': partner.name,
                    'document': partner.vat,
                    'phone': partner.phone,
                    'email': partner.email,
                    'sale_orders': [{
                        'name': so.name,
                        'date': so.date_order,
                        'amount_total': so.amount_total
                    } for so in sale_orders],
                    'invoices': [{
                        'name': inv.name,
                        'date': inv.invoice_date,
                        'amount_due': inv.amount_residual
                    } for inv in invoices]
                })
            report_data.append({
                'group_name': group.name,
                'group_code': group.code,
                'sale_channel': group.sale_channel_id.name,
                'clients': clientes
            })
        return report_data
    
    #Boton para generar el reporte
    def print_credit_report(self):
        return self.env.ref('custom_sales_calyx.report_credit_group').report_action(self)

