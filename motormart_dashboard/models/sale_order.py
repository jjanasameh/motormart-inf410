from odoo import api, fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # How long the customer has left the cart, shown on the recovery dashboard.
    mm_hours_waiting = fields.Integer(string='Hours Waiting', compute='_compute_mm_hours_waiting')

    @api.depends('date_order')
    def _compute_mm_hours_waiting(self):
        now = fields.Datetime.now()
        for order in self:
            if order.date_order:
                order.mm_hours_waiting = int((now - order.date_order).total_seconds() // 3600)
            else:
                order.mm_hours_waiting = 0
