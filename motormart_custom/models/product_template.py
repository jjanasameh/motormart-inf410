from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    vehicle_ids = fields.Many2many('motormart.vehicle', string='Fits Vehicles')
    part_brand = fields.Char(string='Part Brand')
    warranty_months = fields.Integer(string='Warranty (months)', default=12)
