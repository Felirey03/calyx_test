from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    has_credit_control = fields.Boolean(string="Control de crédito")
    credit_group_ids = fields.Many2many(
        'credit.group',           # modelo relacionado
        'credit_group_partner_rel',  # tabla relacional (asegurate que sea consistente)
        'partner_id',             # columna en tabla relacional que apunta a res.partner
        'credit_group_id',        # columna en tabla relacional que apunta a credit.group
        string="Grupos de crédito"
    )
