#!/usr/bin/env python3
"""Import THEO DÕI NVLSX Excel into Odoo.

Usage:
  docker cp "/path/THEO DÕI NVLSX....xlsx" odoo:/tmp/nvlsx.xlsx
  docker exec -i odoo odoo shell -d odoo_tutorial --no-http < scripts/import_nvlsx_data.py
"""
import time

t0 = time.time()
stats = env["smart.nvlsx.importer"].import_file("/tmp/nvlsx.xlsx", skip_existing=True)
env.cr.commit()
print("Import finished in", round(time.time() - t0, 1), "s")
print(stats)
print("Total NVLSX requests:", env["smart.purchase.request"].search_count([("nvlsx_import_key", "!=", False)]))
