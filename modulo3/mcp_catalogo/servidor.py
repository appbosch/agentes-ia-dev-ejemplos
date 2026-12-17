"""Lección 3-3: servidor MCP del catálogo (SDK mcp 2.x; FastMCP ahora se llama MCPServer).

Corre:  python -m modulo3.mcp_catalogo.servidor   ->  http://127.0.0.1:8000/mcp
Solo escucha en tu computadora. Para publicarlo hace falta autenticación (lección 3-3).
"""
from mcp.server.mcpserver import MCPServer

from erp_simulado import almacen, catalogo

mcp = MCPServer("catalogo-distribuidora")


@mcp.tool()
def buscar_producto(texto: str) -> list[dict]:
    """Busca productos del catálogo por descripción o SKU. Devuelve hasta 5."""
    return catalogo.buscar(texto, limite=5)


@mcp.tool()
def consultar_existencias(sku: str) -> dict:
    """Existencias de un SKU exacto en el almacén de Guadalajara."""
    return almacen.existencias(sku)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
