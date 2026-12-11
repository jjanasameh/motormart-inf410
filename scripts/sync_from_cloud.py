"""MotorMart: copy the shop catalogue from the cloud store (edu-miu21.odoo.com)
into your local Odoo 20, using Odoo's JSON-2 API on both sides.

Copies: product categories, shop (website) categories, attributes and variants,
products with their pictures, descriptions and published status, and extra
gallery pictures and sales tax rates. The cloud store is only ever read. Running it again updates
the same records instead of creating new ones.

Does not copy: pages, logo, pricelists, payment, shipping or orders.

Run (Ubuntu VM):   python3 scripts/sync_from_cloud.py
Run (Docker):      docker compose exec odoo python3 /mnt/extra-addons/scripts/sync_from_cloud.py

It asks for two API keys (typing is hidden): one from the cloud store and one
from your local Odoo. Create each under your avatar > My Preferences >
Account Security > New API Key. Keys are never saved.
"""
import getpass
import json
import os
import urllib.error
import urllib.request

READ_ONLY_METHODS = {'search_read', 'fields_get'}


class Odoo:
    """A small JSON-2 client."""

    def __init__(self, url, key, db=None, read_only=False):
        self.url = url.rstrip('/')
        self.read_only = read_only
        self.headers = {'Content-Type': 'application/json', 'Authorization': f'bearer {key}',
                        'User-Agent': 'motormart-sync'}
        if db:
            self.headers['X-Odoo-Database'] = db

    def call(self, model, method, **params):
        if self.read_only and method not in READ_ONLY_METHODS:
            raise RuntimeError(f'Refusing to run {method!r} on the cloud store')
        request = urllib.request.Request(f'{self.url}/json/2/{model}/{method}',
                                         data=json.dumps(params).encode(), headers=self.headers)
        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            try:
                reason = json.load(error).get('message', '')
            except ValueError:
                reason = ''
            raise SystemExit(f'{self.url}: {model}.{method} failed (HTTP {error.code}) {reason}')
        except urllib.error.URLError as error:
            raise SystemExit(f'Cannot reach {self.url}: {error.reason}')

    def read(self, model, fields, domain=(), order=None):
        """search_read the fields from the list that this database has."""
        existing = self.call(model, 'fields_get', attributes=['type'])
        params = {'domain': list(domain), 'fields': [f for f in fields if f in existing]}
        if order:
            params['order'] = order
        return self.call(model, 'search_read', **params)

    def find(self, model, domain):
        rows = self.call(model, 'search_read', domain=domain, fields=['id'], limit=1)
        return rows[0]['id'] if rows else False

    def save(self, model, domain, values):
        """Update the record matching the domain, or create it."""
        record = self.find(model, domain)
        if record:
            self.call(model, 'write', ids=[record], vals=values)
            return record
        return self.call(model, 'create', vals_list=[values])[0]


def values_of(row, *names):
    """The named values of a row, ready to write. Empty values are skipped."""
    values = {}
    for name in names:
        value = row.get(name)
        if isinstance(value, dict) and 'content' in value:  # a picture
            value = value['content']
        if value not in (None, False, ''):
            values[name] = value
    return values


def parent_of(row, field, mapping):
    return mapping[row[field][0]] if row[field] else False


def sync_categories(cloud, local, model, extra_fields):
    """Copy a category tree. Parents come first thanks to the parent_path order."""
    mapping = {}
    for row in cloud.read(model, ['name', 'parent_id', *extra_fields], order='parent_path'):
        parent = parent_of(row, 'parent_id', mapping)
        mapping[row['id']] = local.save(
            model, [['name', '=', row['name']], ['parent_id', '=', parent]],
            {**values_of(row, 'name', *extra_fields), 'parent_id': parent})
    print(f'{model}: {len(mapping)}')
    return mapping


def sync_attributes(cloud, local):
    attributes, values = {}, {}
    cloud_values = cloud.read('product.attribute.value', ['name', 'attribute_id'])
    for row in cloud.read('product.attribute', ['name', 'display_type', 'create_variant']):
        # Several attributes can share a name (Odoo ships its own "Size"), so
        # pick the one that already has the most of the cloud's values.
        names = [v['name'] for v in cloud_values if v['attribute_id'][0] == row['id']]
        candidates = local.call('product.attribute', 'search_read', fields=['id'], domain=[
            ['name', '=', row['name']], ['id', 'not in', list(attributes.values())]])
        if candidates:
            attributes[row['id']] = max(candidates, key=lambda c: len(local.call(
                'product.attribute.value', 'search_read', fields=['id'],
                domain=[['attribute_id', '=', c['id']], ['name', 'in', names]])))['id']
        else:
            attributes[row['id']] = local.call('product.attribute', 'create', vals_list=[
                values_of(row, 'name', 'display_type', 'create_variant')])[0]
    for row in cloud.read('product.attribute.value', ['name', 'attribute_id', 'html_color', 'sequence']):
        attribute = attributes[row['attribute_id'][0]]
        values[row['id']] = local.save(
            'product.attribute.value', [['name', '=', row['name']], ['attribute_id', '=', attribute]],
            {**values_of(row, 'name', 'html_color', 'sequence'), 'attribute_id': attribute})
    print(f'attributes: {len(attributes)}, values: {len(values)}')
    return attributes, values


def sync_taxes(cloud, local):
    """Match sales taxes by rate, so prices with tax are the same on both sides."""
    taxes = {}
    for row in cloud.read('account.tax', ['name', 'amount', 'amount_type'],
                          domain=[['type_tax_use', '=', 'sale']]):
        match = [['type_tax_use', '=', 'sale'], ['amount', '=', row['amount']],
                 ['amount_type', '=', row['amount_type']]]
        taxes[row['id']] = (local.find('account.tax', match) or local.call(
            'account.tax', 'create', vals_list=[{
                **values_of(row, 'name', 'amount', 'amount_type'), 'type_tax_use': 'sale'}])[0])
    print(f'sales taxes: {len(taxes)}')
    return taxes


def sync_products(cloud, local, categories, shop_categories, taxes):
    fields = ['name', 'list_price', 'compare_list_price', 'default_code', 'type', 'sale_ok',
              'is_published', 'website_sequence', 'description_sale', 'description_ecommerce',
              'website_description', 'weight']
    # Pictures are large, so they are read one product at a time.
    rows = cloud.read('product.template', [*fields, 'categ_id', 'public_categ_ids', 'taxes_id'],
                      domain=[['sale_ok', '=', True]])
    products = {}
    for row in rows:
        picture = cloud.read('product.template', ['image_1920'], domain=[['id', '=', row['id']]])[0]
        values = {**values_of(row, *fields), **values_of(picture, 'image_1920'),
                  'is_published': bool(row.get('is_published')),
                  'public_categ_ids': [[6, 0, [shop_categories[c] for c in row['public_categ_ids']]]]}
        if 'taxes_id' in row:
            values['taxes_id'] = [[6, 0, [taxes[t] for t in row['taxes_id'] if t in taxes]]]
        if row['categ_id']:
            values['categ_id'] = categories[row['categ_id'][0]]
        match = ([['default_code', '=', row['default_code']]] if row['default_code']
                 else [['name', '=', row['name']]])
        # Two cloud products may share a name, so each local one is used only once.
        unused = [['id', 'not in', list(products.values())]]
        # Fall back to the name, for products made before they had a reference.
        if not local.find('product.template', match + unused):
            match = [['name', '=', row['name']]]
        match += unused
        products[row['id']] = local.save('product.template', match, values)
        print(f'  {row["name"]}')
    print(f'products: {len(products)}')
    return products


def sync_variants(cloud, local, products, attributes, values):
    for row in cloud.read('product.template.attribute.line',
                          ['product_tmpl_id', 'attribute_id', 'value_ids']):
        product = products.get(row['product_tmpl_id'][0])
        if not product:
            continue
        attribute = attributes[row['attribute_id'][0]]
        local.save('product.template.attribute.line',
                   [['product_tmpl_id', '=', product], ['attribute_id', '=', attribute]],
                   {'product_tmpl_id': product, 'attribute_id': attribute,
                    'value_ids': [[6, 0, [values[v] for v in row['value_ids']]]]})
    # Extra price of a variant, for example a larger wheel size
    for row in cloud.read('product.template.attribute.value',
                          ['product_tmpl_id', 'product_attribute_value_id', 'price_extra']):
        product = products.get(row['product_tmpl_id'][0])
        if product and row['price_extra']:
            value = values[row['product_attribute_value_id'][0]]
            record = local.find('product.template.attribute.value',
                                [['product_tmpl_id', '=', product],
                                 ['product_attribute_value_id', '=', value]])
            if record:
                local.call('product.template.attribute.value', 'write', ids=[record],
                           vals={'price_extra': row['price_extra']})


def sync_gallery(cloud, local, products):
    count, used = 0, []
    # Sequence -1 is Odoo's own copy of the main picture.
    for row in cloud.read('product.image', ['name', 'product_tmpl_id', 'sequence'],
                          domain=[['product_tmpl_id', '!=', False], ['sequence', '!=', -1]]):
        product = products.get(row['product_tmpl_id'][0])
        if not product:
            continue
        match = [['product_tmpl_id', '=', product], ['name', '=', row['name']],
                 ['sequence', '!=', -1]]
        record = local.find('product.image', match + [['id', 'not in', used]])
        if record:
            used.append(record)
        else:
            picture = cloud.read('product.image', ['image_1920'], domain=[['id', '=', row['id']]])[0]
            vals = {**values_of(row, 'name', 'sequence'), **values_of(picture, 'image_1920'),
                    'product_tmpl_id': product}
            used += local.call('product.image', 'create', vals_list=[vals])
            count += 1
    print(f'new gallery pictures: {count}')


def ask(variable, question, default=None, secret=False):
    value = os.environ.get(variable)
    if value:
        return value
    prompt = f'{question} [{default}]: ' if default else f'{question}: '
    return (getpass.getpass(prompt) if secret else input(prompt)).strip() or default


def main():
    cloud = Odoo(os.environ.get('CLOUD_URL', 'https://edu-miu21.odoo.com'),
                 ask('CLOUD_KEY', 'Cloud store API key', secret=True),
                 db=os.environ.get('CLOUD_DB'), read_only=True)
    local_db = ask('LOCAL_DB', 'Local database name', default='motormart_store')
    local = Odoo(os.environ.get('LOCAL_URL', 'http://localhost:8069'),
                 ask('LOCAL_KEY', 'Local API key', secret=True), db=local_db)

    categories = sync_categories(cloud, local, 'product.category', [])
    shop_categories = sync_categories(cloud, local, 'product.public.category',
                                      ['sequence', 'image_1920', 'website_description'])
    attributes, values = sync_attributes(cloud, local)
    taxes = sync_taxes(cloud, local)
    products = sync_products(cloud, local, categories, shop_categories, taxes)
    sync_variants(cloud, local, products, attributes, values)
    sync_gallery(cloud, local, products)
    print('Done.')


if __name__ == '__main__':
    main()
