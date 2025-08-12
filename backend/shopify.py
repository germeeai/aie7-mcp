from __future__ import annotations

import os
from typing import Any, Dict
import httpx


SHOPIFY_STORE_DOMAIN = os.getenv("SHOPIFY_STORE_DOMAIN")
SHOPIFY_STOREFRONT_TOKEN = os.getenv("SHOPIFY_STOREFRONT_TOKEN")
SHOPIFY_API_VERSION = os.getenv("SHOPIFY_API_VERSION", "2024-07")


QUERY_SHOP_AND_PRODUCTS = (
    """
    query ShopAndProducts($first: Int! = 6) {
      shop { name }
      products(first: $first) {
        edges {
          node {
            id
            handle
            title
            featuredImage { url altText }
          }
        }
      }
    }
    """
    .strip()
)


def storefront_request(query: str, variables: Dict[str, Any] | None = None) -> Dict[str, Any]:
    if not SHOPIFY_STORE_DOMAIN or not SHOPIFY_STOREFRONT_TOKEN:
        raise ValueError(
            "Missing SHOPIFY_STORE_DOMAIN or SHOPIFY_STOREFRONT_TOKEN environment variables"
        )

    endpoint = f"https://{SHOPIFY_STORE_DOMAIN}/api/{SHOPIFY_API_VERSION}/graphql.json"
    headers = {
        "Content-Type": "application/json",
        "X-Shopify-Storefront-Access-Token": SHOPIFY_STOREFRONT_TOKEN,
    }

    with httpx.Client(timeout=30) as client:
        response = client.post(
            endpoint,
            headers=headers,
            json={"query": query, "variables": variables or {}},
        )
        response.raise_for_status()
        data = response.json()

    if isinstance(data, dict) and data.get("errors"):
        raise RuntimeError(f"GraphQL errors: {data['errors']}")

    if not isinstance(data, dict) or "data" not in data:
        raise RuntimeError("Unexpected response from Shopify Storefront API")

    return data["data"]


def fetch_shop_and_products(first: int = 6) -> Dict[str, Any]:
    return storefront_request(QUERY_SHOP_AND_PRODUCTS, {"first": first})


