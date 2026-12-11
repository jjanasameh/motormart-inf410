"""Build online/store_head.html: theme.css wrapped for the Odoo Online store,
which cannot install modules. Paste the result into the website's <head> code.

Run after changing theme.css:  python3 motormart_theme/tools/make_online_css.py
"""
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
# The online store cannot serve our files, so the fonts come from the public repo.
FONTS = ('https://raw.githubusercontent.com/yaseen2305547/motormart-inf410/'
         'main/motormart_theme/static/fonts/')

css = (MODULE / 'static/src/css/theme.css').read_text()
css = css.replace('/motormart_theme/static/fonts/', FONTS)
css = css.replace('/motormart_theme/static/src/img/', FONTS.replace('static/fonts/', 'static/src/img/'))
target = MODULE / 'online/store_head.html'
target.parent.mkdir(exist_ok=True)
target.write_text(f'<!-- MotorMart theme. Delete this block to undo. -->\n<style>\n{css}</style>\n')
print(target)
