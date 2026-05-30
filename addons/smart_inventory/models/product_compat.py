"""Helpers for product fields that differ between Odoo 17 and 18."""


def product_storable_domain(env):
    """Search domain for stockable products."""
    if "is_storable" in env["product.product"]._fields:
        return [("is_storable", "=", True)]
    return [("detailed_type", "=", "product")]


def product_is_storable(product):
    if not product:
        return False
    if "is_storable" in product._fields:
        return product.is_storable
    return product.detailed_type == "product"


def product_storable_vals(env, storable=True):
    """Default/create values marking a variant as stockable or not."""
    if "is_storable" in env["product.product"]._fields:
        return {"is_storable": storable}
    return {"detailed_type": "product" if storable else "consu"}


def template_storable_domain(env):
    if "detailed_type" in env["product.template"]._fields:
        return [("detailed_type", "=", "product")]
    return [("product_variant_ids.is_storable", "=", True)]


def product_storable_compute_depends(product_model):
    """@api.depends fields valid on both Odoo 17 and 18."""
    if "is_storable" in product_model._fields:
        return ["is_storable"]
    return ["detailed_type", "type"]


def template_storable_compute_depends(env):
    if "is_storable" in env["product.product"]._fields:
        return ["product_variant_ids.is_storable"]
    return ["detailed_type", "product_variant_ids"]


def template_is_storable(template):
    if not template:
        return False
    if "detailed_type" in template._fields:
        return template.detailed_type == "product"
    if template.product_variant_ids:
        return product_is_storable(template.product_variant_ids[0])
    return False
