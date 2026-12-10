{
    'name': 'MotorMart Auto Parts',
    'version': '20.0.1.1.0',
    'category': 'Website/eCommerce',
    'summary': 'Vehicle fitment, Parts Finder and MotorMart website theme',
    'description': """
MotorMart Auto Parts
====================
* Car Models with workflow (Draft / Active / Archived)
* Fitment tab on products (compatible vehicles, brand, warranty)
* Parts Finder page on the website: choose your car and year, see the parts that fit
* Custom website CSS theme, logo and favicon
""",
    'author': 'MotorMart Team (INF410)',
    'depends': ['base', 'product', 'website', 'website_sale'],
    'data': [
        'security/ir.access.csv',
        'data/vehicle_data.xml',
        'data/website_data.xml',
        'views/vehicle_views.xml',
        'views/product_views.xml',
        'views/menus.xml',
        'views/website_templates.xml',
    ],
    'assets': {
        'web.assets_backend': ['motormart_custom/static/src/css/motormart.css'],
        'web.assets_frontend': ['motormart_custom/static/src/css/motormart_website.css'],
    },
    'application': True,
    'installable': True,
    'license': 'LGPL-3',
}
