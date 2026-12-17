"""Herramientas del agente de cotizaciones (módulo 2)."""
from erp_simulado import almacen, catalogo, precios


def buscar_producto(texto: str) -> list[dict]:
    """Busca productos del catálogo por descripción o por SKU.

    Úsala primero, con lo que escribió el cliente.

    Args:
        texto: descripción o SKU, por ejemplo "válvula de bola 2 pulgadas" o "VAL-200".
    Returns:
        Hasta 5 productos con sku, descripcion y unidad.
    """
    return catalogo.buscar(texto, limite=5)


def consultar_existencias(sku: str) -> dict:
    """Existencias disponibles de un producto en el almacén de Guadalajara.

    Úsala después de buscar_producto, con el SKU exacto (por ejemplo "VAL-200").
    No sirve para buscar por descripción.
    """
    return almacen.existencias(sku)


def precio_cliente(rfc: str, sku: str) -> dict:
    """Precio de lista de un SKU para un cliente, en MXN sin IVA.

    Args:
        rfc: RFC del cliente.
        sku: SKU exacto.
    """
    return precios.precio(rfc, sku)


HERRAMIENTAS = {f.__name__: f for f in (buscar_producto, consultar_existencias, precio_cliente)}
