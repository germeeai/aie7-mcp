from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
import os
import json
from typing import Any, Dict
from dice_roller import DiceRoller
from backend.shopify import fetch_shop_and_products, storefront_request

load_dotenv()

mcp = FastMCP("mcp-server")
client = TavilyClient(os.getenv("TAVILY_API_KEY"))

@mcp.tool()
def web_search(query: str) -> str:
    """Search the web for information about the given query"""
    search_results = client.get_search_context(query=query)
    return search_results

@mcp.tool()
def roll_dice(notation: str, num_rolls: int = 1) -> str:
    """Roll the dice with the given notation"""
    roller = DiceRoller(notation, num_rolls)
    return str(roller)

"""
Add your own tool here, and then use it through Cursor!
"""

@mcp.tool()
def shopify_shop_and_products(first: int = 6) -> Dict[str, Any]:
    """Fetch shop name and first N products via Shopify Storefront API.

    Requires env: SHOPIFY_STORE_DOMAIN, SHOPIFY_STOREFRONT_TOKEN (and optional SHOPIFY_API_VERSION).
    """
    return fetch_shop_and_products(first)

@mcp.tool()
def shopify_graphql(query: str, variables_json: str = "{}") -> Dict[str, Any]:
    """Run an arbitrary Shopify Storefront GraphQL query.

    - query: GraphQL string
    - variables_json: JSON string for variables (e.g. "{\"first\": 5}")
    """
    try:
        variables = json.loads(variables_json) if variables_json else {}
        if not isinstance(variables, dict):
            raise ValueError("variables_json must decode to an object")
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"Invalid variables_json: {exc}") from exc

    return storefront_request(query, variables)

if __name__ == "__main__":
    mcp.run(transport="stdio")