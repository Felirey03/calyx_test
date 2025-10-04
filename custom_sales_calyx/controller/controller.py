from odoo import http
from odoo.http import request

class CreditGroupController(http.Controller):

    @http.route('/api/credit_group', type='json', auth='none', methods=['POST'], csrf=False)
    def create_credit_group(self, **kwargs):
        """
        Endpoint para crear un grupo de credito desde un tercero.
        Recibe JSON con los campos del modelo credit.group
        Devuelve JSON con: name, code, sale_channel, credito_global
        """
        try:
            group = request.env['credit.group'].sudo().create(kwargs)

            response = {
                'success': True,
                'id': group.id,
                'name': group.name,
                'code': group.code,
                'sale_channel': group.sale_channel_id.name if group.sale_channel_id else False,
                'credito_global': group.global_credit
            }
            return response

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
