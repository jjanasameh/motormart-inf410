"""MotorMart: copy product categories and products from the cloud store
(edu-miu21.odoo.com) into your local Odoo 20, using Odoo's XML-RPC API.

Run it inside the Docker container (from the project folder):
    docker compose exec odoo python3 /mnt/extra-addons/scripts/sync_from_cloud.py

It asks for your cloud login email and API key (the key is hidden while you type).
Create the key on the cloud store: avatar > My Preferences > Account Security > New API Key.
"""
import getpass
import os
import xmlrpc.client

CLOUD_URL = os.environ.get('CLOUD_URL', 'https://edu-miu21.odoo.com')
CLOUD_DB = os.environ.get('CLOUD_DB', 'edu-miu21')
LOCAL_URL = os.environ.get('LOCAL_URL', 'http://localhost:8069')


def ask(var, question, secret=False, default=None):
    value = os.environ.get(var)
    if value:
        return value
    prompt = f'{question}' + (f' [{default}]' if default else '') + ': '
    value = getpass.getpass(prompt) if secret else input(prompt)
    return value.strip() or default


def connect(url, db, user, secret):
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common', allow_none=True)
    uid = common.authenticate(db, user, secret, {})
    if not uid:
        raise SystemExit(f'Login failed for {url} (database "{db}", user "{user}"). Check the details and try again.')
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object', allow_none=True)
    print(f'Connected to {url} as {user}')
    return lambda model, method, *args, **kw: models.execute_kw(db, uid, secret, model, method, list(args), kw)


print('--- Cloud store (source) ---')
cloud = connect(CLOUD_URL, CLOUD_DB,
                ask('CLOUD_USER', 'Cloud login email'),
                ask('CLOUD_KEY', 'Cloud API key (hidden)', secret=True))
print('--- Local Odoo (destination) ---')
local = connect(LOCAL_URL,
                ask('LOCAL_DB', 'Local database name', default='motormart'),
                ask('LOCAL_USER', 'Local login', default='admin'),
                ask('LOCAL_PASSWORD', 'Local password (hidden)', secret=True))

# 1. Product categories (parents first, so each parent already exists)
cat_map = {}
for cat in cloud('product.category', 'search_read', [], fields=['name', 'parent_id'], order='parent_path'):
    parent = cat_map.get(cat['parent_id'][0]) if cat['parent_id'] else False
    found = local('product.category', 'search', [('name', '=', cat['name']), ('parent_id', '=', parent)], limit=1)
    cat_map[cat['id']] = found[0] if found else local('product.category', 'create', {'name': cat['name'], 'parent_id': parent})
print(f'Categories copied: {len(cat_map)}')

# 2. Products: create new ones, update existing ones (matched by name)
created = updated = 0
for p in cloud('product.template', 'search_read', [('sale_ok', '=', True)],
               fields=['name', 'list_price', 'default_code', 'categ_id', 'description_sale']):
    vals = {
        'name': p['name'],
        'list_price': p['list_price'],
        'default_code': p['default_code'] or False,
        'description_sale': p['description_sale'] or False,
    }
    if p['categ_id'] and p['categ_id'][0] in cat_map:
        vals['categ_id'] = cat_map[p['categ_id'][0]]
    found = local('product.template', 'search', [('name', '=', p['name'])], limit=1)
    if found:
        local('product.template', 'write', found, vals)
        updated += 1
    else:
        local('product.template', 'create', vals)
        created += 1
    print(f'  {p["name"]}  ({p["list_price"]} LE)')

print(f'Done. Products created: {created}, updated: {updated}')
