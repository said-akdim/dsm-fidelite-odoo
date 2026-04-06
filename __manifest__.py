{
    'name': 'DSM Fidelite',
    'version': '18.0.1.0.0',
    'category': 'Point of Sale',
    'summary': 'Carte de fidelite digitale pour la Librairie DSM',
    'author': 'DSM Librairie',
    'depends': ['base', 'sale', 'product', 'point_of_sale'],
    'data': [
        'security/ir.model.access.csv',
        'views/res_partner_views.xml',
        'views/dsm_fidelite_views.xml',
    ],
    'installable': True,
    'auto_install': False,
    'license': 'LGPL-3',
}
