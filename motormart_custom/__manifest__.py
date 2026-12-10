{
    'name': 'MotorMart Auto Parts',
    'version': '20.0.1.0.0',
    'category': 'Website/eCommerce',
    'summary': 'Vehicle fitment for MotorMart auto parts',
    'description': 'Stores car makes and models and links each part to the vehicles it fits.',
    'depends': ['base', 'product'],
    'data': [
        'security/ir.access.csv',
        'data/vehicle_data.xml',
        'views/vehicle_views.xml',
        'views/product_views.xml',
        'views/menus.xml',
    ],
    'assets': {
        'web.assets_backend': ['motormart_custom/static/src/css/motormart.css'],
    },
    'application': True,
    'installable': True,
    'author': 'MotorMart Team (INF410)',
    'license': 'LGPL-3',
}
