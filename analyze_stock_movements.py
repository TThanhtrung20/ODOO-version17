import xmlrpc.client
from datetime import datetime, timedelta


ODOO_URL = "http://localhost:8069"
ODOO_DB = "odoo_tutorial"
ODOO_USERNAME = "admin@example.com"
ODOO_PASSWORD = "admin123"
WINDOW_DAYS = 30


def connect():
    common = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/common")
    uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_PASSWORD, {})
    if not uid:
        raise RuntimeError("Authentication failed")
    models = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/object")
    return uid, models


def search_read(models, uid, model, domain, fields, **kwargs):
    return models.execute_kw(
        ODOO_DB,
        uid,
        ODOO_PASSWORD,
        model,
        "search_read",
        [domain],
        {"fields": fields, **kwargs},
    )


def get_location_usage(models, uid, moves):
    location_ids = set()
    for move in moves:
        for field in ("location_id", "location_dest_id"):
            value = move.get(field)
            if value:
                location_ids.add(value[0])

    if not location_ids:
        return {}

    locations = search_read(
        models,
        uid,
        "stock.location",
        [["id", "in", list(location_ids)]],
        ["usage"],
        limit=len(location_ids),
    )
    return {location["id"]: location["usage"] for location in locations}


def parse_dt(value):
    if not value:
        return None
    return datetime.fromisoformat(value)


def main():
    uid, models = connect()

    print("=" * 80)
    print("STOCK MOVEMENT ANALYSIS")
    print("=" * 80)

    products = search_read(
        models,
        uid,
        "product.product",
        [["type", "=", "product"]],
        ["id", "name", "default_code", "qty_available", "smart_min_qty", "smart_max_qty"],
        limit=1000,
    )
    print(f"\nAnalyzing {len(products)} storable products...\n")

    since = datetime.now() - timedelta(days=WINDOW_DAYS)
    product_stats = {}

    for product in products:
        moves = search_read(
            models,
            uid,
            "stock.move",
            [
                ["product_id", "=", product["id"]],
                ["state", "=", "done"],
            ],
            ["product_qty", "date", "location_id", "location_dest_id"],
            limit=1000,
            order="date desc",
        )
        usage_by_location = get_location_usage(models, uid, moves)

        total_out = 0.0
        total_in = 0.0
        recent_out = 0.0
        recent_in = 0.0

        for move in moves:
            source_usage = usage_by_location.get(move["location_id"][0]) if move.get("location_id") else None
            dest_usage = (
                usage_by_location.get(move["location_dest_id"][0])
                if move.get("location_dest_id")
                else None
            )
            qty = move.get("product_qty") or 0.0
            move_date = parse_dt(move.get("date"))
            is_recent = bool(move_date and move_date >= since)

            if source_usage == "internal" and dest_usage != "internal":
                total_out += qty
                if is_recent:
                    recent_out += qty
            elif source_usage != "internal" and dest_usage == "internal":
                total_in += qty
                if is_recent:
                    recent_in += qty

        net_usage = max(0.0, total_out - total_in)
        recent_usage = max(0.0, recent_out - recent_in)
        daily_usage = recent_usage / WINDOW_DAYS

        product_stats[product["id"]] = {
            "name": product["name"] or "",
            "code": product["default_code"] or "",
            "current_qty": product["qty_available"] or 0.0,
            "current_min": product["smart_min_qty"] or 0.0,
            "current_max": product["smart_max_qty"] or 0.0,
            "total_moves": len(moves),
            "total_out": total_out,
            "total_in": total_in,
            "net_usage": net_usage,
            "recent_usage": recent_usage,
            "daily_usage": daily_usage,
        }

    active_products = {k: v for k, v in product_stats.items() if v["daily_usage"] > 0}
    dormant_products = {k: v for k, v in product_stats.items() if v["daily_usage"] == 0}

    print(f"Active products in last {WINDOW_DAYS} days: {len(active_products)}")
    print(f"Dormant products in last {WINDOW_DAYS} days: {len(dormant_products)}")

    print(f"\n{'Code':<15} {'Name':<30} {'Current':>10} {'Daily Use':>12} {'Moves':>8}")
    print("-" * 82)
    for product_id in sorted(
        active_products,
        key=lambda item: active_products[item]["daily_usage"],
        reverse=True,
    )[:15]:
        stats = active_products[product_id]
        print(
            f"{stats['code'][:15]:<15} "
            f"{stats['name'][:30]:<30} "
            f"{stats['current_qty']:>10.2f} "
            f"{stats['daily_usage']:>12.2f} "
            f"{stats['total_moves']:>8}"
        )

    optimized = {}
    for product_id, stats in product_stats.items():
        if stats["daily_usage"] > 0:
            min_qty = max(2, round(stats["daily_usage"] * 7))
            max_qty = max(min_qty + 5, round(stats["daily_usage"] * 30))
        else:
            min_qty = 1
            max_qty = 5
        optimized[product_id] = {"min": min_qty, "max": max_qty}

    with open("optimization_plan.txt", "w", encoding="utf-8") as output:
        output.write(f"Total products to optimize: {len(optimized)}\n")
        output.write(f"Active products: {len(active_products)}\n")
        output.write(f"Dormant products: {len(dormant_products)}\n")
        output.write(f"Window days: {WINDOW_DAYS}\n\n")
        output.write("id|code|name|current_qty|current_min|current_max|new_min|new_max|daily_usage\n")
        for product_id, thresholds in optimized.items():
            stats = product_stats[product_id]
            output.write(
                f"{product_id}|{stats['code']}|{stats['name']}|"
                f"{stats['current_qty']}|{stats['current_min']}|{stats['current_max']}|"
                f"{thresholds['min']}|{thresholds['max']}|{stats['daily_usage']:.4f}\n"
            )

    print("\nOptimization plan saved to optimization_plan.txt")
    print("This script only analyzes data; it does not update Odoo records.")


if __name__ == "__main__":
    main()
