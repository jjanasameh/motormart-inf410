"""Copy product categories and products from the MotorMart cloud store
(Odoo SaaS) into the local Odoo 20 database, using Odoo's XML-RPC API.

Set these before running (never commit them):
  CLOUD_URL, CLOUD_DB, CLOUD_USER, CLOUD_KEY   (API key: avatar > My Preferences > Account Security > New API Key)
  LOCAL_URL (default http://localhost:8069), LOCAL_DB, LOCAL_USER, LOCAL_PASSWORD
"""
import os
import xmlrpc.client


def connect(url, db, user, secret):
    common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
    uid = common.authenticate(db, user, secret, {})
    if not uid:
        raise SystemExit(f'Login failed for {url}')
    models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')
    return lambda model, method, *args, **kw: models.execute_kw(db, uid, secret, model, method, list(args), kw)


cloud = connect(os.environ['CLOUD_URL'], os.environ['CLOUD_DB'],
                os.environ['CLOUD_USER'], os.environ['CLOUD_KEY'])
local = connect(os.environ.get('LOCAL_URL', 'http://localhost:8069'), os.environ['LOCAL_DB'],
                os.environ['LOCAL_USER'], os.environ['LOCAL_PASSWORD'])

# 1. Product categories (parents first, so parent_id can be mapped)
cat_map = {}
for cat in cloud('product.category', 'search_read', [], fields=['name', 'parent_id'], order='parent_path'):
    parent = cat_map.get(cat['parent_id'][0]) if cat['parent_id'] else False
    found = local('product.category', 'search', [('name', '=', cat['name']), ('parent_id', '=', parent)], limit=1)
    cat_map[cat['id']] = found[0] if found else local('product.category', 'create', {'name': cat['name'], 'parent_id': parent})

# 2. Products (create new ones, update prices of existing ones)
created = updated = 0
for p in cloud('product.template', 'search_read', [('sale_ok', '=', True)],
               fields=['name', 'list_price', 'default_code', 'categ_id', 'description_sale']):
    vals = {
        'name': p['name'],
        'list_price': p['list_price'],
        'default_code': p['default_code'] or False,
        'categ_id': cat_map.get(p['categ_id'][0]) if p['categ_id'] else False,
        'description_sale': p['description_sale'] or False,
    }
    found = local('product.template', 'search', [('name', '=', p['name'])], limit=1)
    if found:
        local('product.template', 'write', found, vals)
        updated += 1
    else:
        local('product.template', 'create', vals)
        created += 1

print(f'Categories: {len(cat_map)} | products created: {created}, updated: {updated}')
