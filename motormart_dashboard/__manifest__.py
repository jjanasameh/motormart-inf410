{
    'name': 'MotorMart Dashboards',
    'version': '20.0.1.0.0',
    'category': 'Website/eCommerce',
    'summary': 'Top-selling products and abandoned cart recovery',
    'author': 'MotorMart Team (INF410)',
    # motormart_custom provides the MotorMart app menu we add to.
    'depends': ['motormart_custom', 'website_sale'],
    'data': [
        'views/top_products_views.xml',
        'views/abandoned_cart_views.xml',
        'views/menus.xml',
    ],
    'license': 'LGPL-3',
}
