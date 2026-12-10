{
    'name': 'MotorMart Theme',
    'summary': 'Custom website styling and favicon for the MotorMart store',
    'version': '20.0.1.0.0',
    'category': 'Website/eCommerce',
    'author': 'MotorMart Team (INF410)',
    'license': 'LGPL-3',
    'depends': ['website', 'website_sale'],
    'assets': {
        # Compiled before the stylesheets, after website's own colour files
        'web._assets_primary_variables': [
            'motormart_theme/static/src/scss/palette.scss',
        ],
        'web.assets_frontend': [
            'motormart_theme/static/src/css/theme.css',
        ],
    },
    'post_init_hook': 'post_init_hook',
    'installable': True,
}
