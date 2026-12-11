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
        express = self.env.ref('motormart_store_setup.express_carrier')
        express.fixed_price = 250.0
        express.allow_cash_on_delivery = True
        express.state_ids = self.env.ref('base.eg').state_ids.filtered(
            lambda state: state.name in ('Cairo', 'Giza'))
        self._motormart_setup_taxes(carrier | express)
        # Payment: cash on delivery and bank transfer
        for xml_id in ('delivery.payment_provider_cod', 'payment.payment_provider_transfer'):
            provider = self.env.ref(xml_id)
            provider.write({'active': True, 'is_published': True})
            provider._activate_default_pms()

    @api.model
    def _motormart_setup_taxes(self, carriers):
        """Local customers pay local VAT, on delivery too."""
        company = self.env.company
        if not company.country_id:
            return
        # The default accounting setup treats the United States as "Domestic",
        # which made Egyptian customers tax-free foreigners.
        domestic = self.env['account.fiscal.position'].search(
            [('company_id', '=', company.id), ('auto_apply', '=', True), ('country_id', '!=', False)],
            order='sequence', limit=1)
        domestic.country_id = company.country_id
        vat = self.env['account.tax'].search(
            [('company_id', '=', company.id), ('type_tax_use', '=', 'sale'), ('amount', '=', 14)], limit=1)
        if vat and company.country_id.code == 'EG':
            carriers.product_id.taxes_id = vat
            # The tax line on the cart shows the group name, so give 14% its own.
            group = self.env['account.tax.group'].search(
                [('name', '=', 'VAT 14%'), ('company_id', '=', company.id)], limit=1)
            vat.tax_group_id = group or vat.tax_group_id.copy({'name': 'VAT 14%'})
