# MotorMart Auto Parts – INF410 Phase 2

Custom Odoo 20 module for the MotorMart store (wheels, brakes, engines, exhausts).

## What is inside
| Path | Purpose |
|---|---|
| `motormart_custom/` | Odoo 20 module: `motormart.vehicle` model (car make/model/years), a **Fitment** tab on products, list/form/search views, statusbar workflow, menus, backend CSS, app icon |
| `motormart_custom/controllers/parts_finder.py` | **Parts Finder** website page (`/parts-finder`): pick car + year, see only parts that fit (business logic in `models/vehicle.py`) |
| `motormart_custom/static/src/css/motormart_website.css` | Styling for the Parts Finder page |
| `motormart_store_setup/` | Shop setup (task 1): 250 EGP standard and express delivery (plus 14% VAT), cash on delivery, bank transfer, favourites list |
| `motormart_theme/` | Website theme (tasks 7 and 8): colour palette, CSS, fonts and favicon |
| `motormart_theme/online/store_head.html` | The same CSS, to paste into the Odoo Online store (built by `tools/make_online_css.py`) |
| `motormart_dashboard/` | Bonus dashboards: top-selling products and abandoned cart recovery (**MotorMart → Dashboards**) |
| `scripts/sync_from_cloud.py` | JSON-2 integration: copies the shop catalogue from the cloud store into the local database |

## Quick start with Docker Desktop (Windows / Mac)
1. Download this repo (Code → Download ZIP) and extract it.
2. Open a terminal in the extracted folder and run `docker compose up -d`.
3. Open http://localhost:8069, create a database, then Apps → search **MotorMart** → activate **MotorMart Auto Parts** and **MotorMart Website Theme**.

Stop it with `docker compose down`.

## Setup on the Ubuntu VM (same as Labs 7–8)
```bash
cd ~/odoo20/custom_addons
git clone <this-repo-url> motormart
```
Add the folder to `addons_path` in `~/odoo20.conf`:
```
addons_path = ~/odoo20/addons,~/odoo20/odoo/addons,~/odoo20/custom_addons,~/odoo20/custom_addons/motormart
```
Restart Odoo from PyCharm → Apps → Update Apps List → install **MotorMart Auto Parts** and **MotorMart Website Theme**.

## Sync data from the cloud store
With your local Odoo running:
```bash
python3 scripts/sync_from_cloud.py
```
It asks for an API key from the cloud store and one from your local Odoo, then
copies categories, variants, products, pictures and published status over the
JSON-2 API. The cloud store is only read. Never commit passwords or API keys.

## Team workflow
Each member works on a branch named after their task, then opens a pull request into `main`.

## Screenshots (tested on Odoo 20.0)
![Parts Finder](docs/parts_finder.png)
![Wrong year check](docs/parts_finder_wrong_year.png)
![Car models list](docs/car_models_list.png)
![Car model form](docs/car_model_form.png)
