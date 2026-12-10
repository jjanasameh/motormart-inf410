from odoo import api, fields, models
from odoo.exceptions import ValidationError


class MotorMartVehicle(models.Model):
    _name = 'motormart.vehicle'
    _description = 'Car Model'
    _order = 'make, name'

    name = fields.Char(string='Model', required=True)
    make = fields.Char(required=True)
    year_from = fields.Integer(required=True, default=2015)
    year_to = fields.Integer(required=True, default=2025)
    body_type = fields.Selection([
        ('sedan', 'Sedan'),
        ('hatchback', 'Hatchback'),
        ('suv', 'SUV'),
        ('pickup', 'Pickup'),
    ], default='sedan')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('archived', 'Archived'),
    ], default='draft')
    product_ids = fields.Many2many('product.template', string='Compatible Parts')
    product_count = fields.Integer(compute='_compute_product_count')

    @api.depends('product_ids')
    def _compute_product_count(self):
        for rec in self:
            rec.product_count = len(rec.product_ids)

    @api.depends('make', 'name', 'year_from', 'year_to')
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f'{rec.make} {rec.name} ({rec.year_from}-{rec.year_to})'

    @api.constrains('year_from', 'year_to')
    def _check_years(self):
        for rec in self:
            if rec.year_from > rec.year_to:
                raise ValidationError('"Year from" must be before "Year to".')

    def action_activate(self):
        self.state = 'active'

    def action_archive_vehicle(self):
        self.state = 'archived'
