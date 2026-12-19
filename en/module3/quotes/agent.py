"""Lessons 3-2 and 3-3: the agent in ADK. Run with:  adk web module3   or   adk run module3/quotes

With USE_MCP=1 it takes the catalog from the MCP server (run first: python -m module3.mcp_catalog.server).
"""
import os

from dotenv import load_dotenv
from google.adk.agents import Agent

from .instructions import INSTRUCTIONS
from .tools import check_stock, customer_price, search_product

load_dotenv()

if os.getenv("PROVIDER") == "ollama":
    from google.adk.models.lite_llm import LiteLlm  # requires google-adk[extensions]
    model = LiteLlm(model="ollama_chat/" + os.getenv("LOCAL_MODEL", "gemma3"))
else:
    model = os.getenv("CLOUD_MODEL", "gemini-3.6-flash")

if os.getenv("USE_MCP") == "1":
    from google.adk.tools.mcp_tool import McpToolset
    from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

    mcp_catalog = McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=os.getenv("MCP_CATALOG_URL", "http://127.0.0.1:8000/mcp")),
        tool_filter=["search_product", "check_stock"],
    )
    tools = [mcp_catalog, customer_price]
else:
    tools = [search_product, check_stock, customer_price]

root_agent = Agent(name="quotes", model=model, instruction=INSTRUCTIONS, tools=tools)
