"""Lección 3-2 y 3-3: el agente en ADK. Corre con:  adk web modulo3   o   adk run modulo3/cotizaciones

Con USAR_MCP=1 toma el catálogo del servidor MCP (corre antes: python -m modulo3.mcp_catalogo.servidor).
"""
import os

from dotenv import load_dotenv
from google.adk.agents import Agent

from .herramientas import buscar_producto, consultar_existencias, precio_cliente
from .instrucciones import INSTRUCCIONES

load_dotenv()

if os.getenv("PROVEEDOR") == "ollama":
    from google.adk.models.lite_llm import LiteLlm  # requiere google-adk[extensions]
    modelo = LiteLlm(model="ollama_chat/" + os.getenv("MODELO_LOCAL", "gemma3"))
else:
    modelo = os.getenv("MODELO_NUBE", "gemini-3.6-flash")

if os.getenv("USAR_MCP") == "1":
    from google.adk.tools.mcp_tool import McpToolset
    from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

    catalogo_mcp = McpToolset(
        connection_params=StreamableHTTPConnectionParams(url=os.getenv("MCP_CATALOGO_URL", "http://127.0.0.1:8000/mcp")),
        tool_filter=["buscar_producto", "consultar_existencias"],
    )
    herramientas = [catalogo_mcp, precio_cliente]
else:
    herramientas = [buscar_producto, consultar_existencias, precio_cliente]

root_agent = Agent(name="cotizaciones", model=modelo, instruction=INSTRUCCIONES, tools=herramientas)
