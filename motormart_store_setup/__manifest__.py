{
    'name': 'MotorMart Store Setup',
    'version': '20.0.1.2.0',
    'category': 'Website/eCommerce',
    'summary': 'Payment, shipping, cart and favourites for the MotorMart shop',
    'author': 'MotorMart Team (INF410)',
    # website_sale includes the cart and favourites list; delivery brings cash on delivery.
    'depends': ['website_sale', 'delivery', 'payment_custom'],
    'data': ['data/store_setup.xml'],
    'license': 'LGPL-3',
}
