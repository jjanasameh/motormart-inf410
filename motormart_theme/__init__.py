from odoo.tools import file_open
from odoo.tools.binary import BinaryBytes


def post_init_hook(env):
    """Store the MotorMart favicon on the default website (runs once, at install).

    A normal XML <record> cannot do this: base.default_website is flagged
    "noupdate", so Odoo ignores later data changes to it. Writing through the
    ORM works, and website.write() converts the PNG into a 256x256 .ico.
    """
    website = env.ref('base.default_website')
    with file_open('motormart_theme/static/src/img/favicon.png', 'rb') as icon:
        website.favicon = BinaryBytes(icon.read(), filename='motormart.ico')
