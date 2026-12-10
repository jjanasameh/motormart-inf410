from odoo import http
from odoo.http import request


class PartsFinder(http.Controller):

    @http.route('/parts-finder', type='http', auth='public', website=True, sitemap=True)
    def parts_finder(self, vehicle_id=None, year=None, **kw):
        Vehicle = request.env['motormart.vehicle'].sudo()
        vehicles = Vehicle.search([('state', '=', 'active')])

        vehicle = Vehicle.browse()
        if vehicle_id and vehicle_id.isdigit():
            vehicle = vehicles.filtered(lambda v: v.id == int(vehicle_id))

        year_int = int(year) if year and year.isdigit() else None
        parts = request.env['product.template']
        message = False
        if vehicle:
            if year_int and not vehicle.covers_year(year_int):
                message = (f'The {vehicle.make} {vehicle.name} was made from {vehicle.year_from} '
                           f'to {vehicle.year_to}. Please check your car year.')
            else:
                parts = vehicle.get_fitting_parts(year_int)
                if not parts:
                    message = 'No parts are listed for this car yet. Contact us and we will find it for you.'

        return request.render('motormart_custom.parts_finder_page', {
            'vehicles': vehicles,
            'vehicle': vehicle,
            'year': year_int,
            'parts': parts,
            'message': message,
        })
