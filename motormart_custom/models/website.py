from odoo import api, models
from odoo.tools import BinaryBytes, file_open


class Website(models.Model):
    _inherit = 'website'

    @api.model
    def _motormart_apply_branding(self):
        """Store the MotorMart favicon and logo in the database for every website,
        replacing Odoo's default icon. Runs on module install and upgrade."""
        with file_open('motormart_custom/static/src/img/favicon.png', 'rb') as f:
            favicon = BinaryBytes(f.read(), 'favicon.png')
        with file_open('motormart_custom/static/src/img/logo.png', 'rb') as f:
            logo = BinaryBytes(f.read(), 'logo.png')
        self.search([]).write({'favicon': favicon, 'logo': logo, 'name': 'MotorMart Auto Parts'})
