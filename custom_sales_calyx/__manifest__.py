{
    'name': 'Custom Sales Calyx',
    'version': '15.0.1.0.0',
    'summary': 'Personalizacion del módulo de Ventas',
    'description': """
Modulo custom_sales_calyx
=========================

Este modulo es una personalización del modulo de Ventas en Odoo 15.  
Incluye adaptaciones y desarrollos específicos solicitados para la prueba técnica de Calyx.
""",
    'author': 'Felipe Reynoso',
    'website': 'https://github.com/felipereynoso',
    'category': 'Sales',
    'depends': ['base', 'sale', 'stock', 'account', 'sale_management'],
    'data': [
        #Seguridad y permisos
        'security/sales_channels_security.xml',
        'security/credit_groups_security.xml',
        'security/res_partner_credit_security.xml',

        #Secuencia para codigos de canales de venta
        'data/sequence_data.xml',
        'data/credit_group_secuence.xml',

        #Menu y vistas de canales de venta
        'views/sales_channel_menu.xml',
        'views/sales_channels_views.xml',

        #Modificaciones en vistas de venta, factura y stock
        'views/sales_order_views.xml',
        'views/account_move_views.xml',
        'views/stock_picking_views.xml',

        #Vistas y menu de grupos de credito
        'views/credit_groups_views.xml',  
        'views/credit_group_menu.xml',
        'views/res_partner_credit_views.xml',
        'views/report_credit_group.xml',   
    ],
    
    
    'application': False,
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
