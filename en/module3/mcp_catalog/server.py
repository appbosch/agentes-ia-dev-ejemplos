"""Lesson 3-3: the catalog's MCP server (mcp SDK 2.x; FastMCP is now called MCPServer).

Run:  python -m module3.mcp_catalog.server   ->  http://127.0.0.1:8000/mcp
It only listens on your computer. Publishing it requires authentication (lesson 3-3).
"""
from mcp.server.mcpserver import MCPServer

from mock_erp import catalog, warehouse

mcp = MCPServer("distributor-catalog")


@mcp.tool()
def search_product(text: str) -> list[dict]:
    """Searches catalog products by description or SKU. Returns up to 5."""
    return catalog.search(text, limit=5)


@mcp.tool()
def check_stock(sku: str) -> dict:
    """Stock of an exact SKU in the Guadalajara warehouse."""
    return warehouse.stock(sku)


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
