from odoo import api, models


class Website(models.Model):
    _inherit = 'website'

    @api.model
    def _motormart_setup_store(self):
        """Set up shipping and payment. Runs on module install and upgrade."""
        # Shipping: one flat rate for all of Egypt, payable in cash on arrival
        carrier = self.env.ref('delivery.free_delivery_carrier')
        carrier.write({
            'name': 'Standard Delivery (all Egypt)',
            'delivery_type': 'fixed',
            'fixed_price': 250.0,
            'is_published': True,
        })
        # Written separately: changing delivery_type switches this option off.
        carrier.allow_cash_on_delivery = True
        # Payment: cash on delivery and bank transfer
        for xml_id in ('delivery.payment_provider_cod', 'payment.payment_provider_transfer'):
            provider = self.env.ref(xml_id)
            provider.write({'active': True, 'is_published': True})
            provider._activate_default_pms()
