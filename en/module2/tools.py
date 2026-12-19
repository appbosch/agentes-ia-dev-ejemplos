"""Tools of the quotes agent (module 2)."""
from mock_erp import catalog, prices, warehouse


def search_product(text: str) -> list[dict]:
    """Searches catalog products by description or by SKU.

    Use it first, with what the customer wrote.

    Args:
        text: description or SKU, for example "2 inch ball valve" or "VAL-200".
    Returns:
        Up to 5 products with sku, description and unit.
    """
    return catalog.search(text, limit=5)


def check_stock(sku: str) -> dict:
    """Available stock of a product in the Guadalajara warehouse.

    Use it after search_product, with the exact SKU (for example "VAL-200").
    It doesn't work for searching by description.
    """
    return warehouse.stock(sku)


def customer_price(rfc: str, sku: str) -> dict:
    """List price of a SKU for a customer, in MXN before VAT.

    Args:
        rfc: the customer's RFC (Mexican tax ID).
        sku: exact SKU.
    """
    return prices.price(rfc, sku)


TOOLS = {f.__name__: f for f in (search_product, check_stock, customer_price)}
