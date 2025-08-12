from __future__ import annotations

import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

from langchain.chat_models import init_chat_model
from typing import Any, Dict



async def main() -> None:
    model = init_chat_model("openai:gpt-4.1")

    client = MultiServerMCPClient(
        {
            "local_mcp": {
                "command": "python",
                # Use absolute path to your server.py
                "args": [
                    "/Users/germee/Desktop/desktop/courses/aie7-MCP-Session/server.py",
                ],
                "transport": "stdio",
            }
        }
    )

    tools = await client.get_tools()

    def call_model(state: MessagesState):
        response = model.bind_tools(tools).invoke(state["messages"])
        return {"messages": response}

    builder = StateGraph(MessagesState)
    builder.add_node(call_model)
    builder.add_node(ToolNode(tools))
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges(
        "call_model",
        tools_condition,
    )
    builder.add_edge("tools", "call_model")
    graph = builder.compile()

    # Ask the agent to use the Shopify tool
    shopify_agent_result = await graph.ainvoke({
        "messages": (
            "Use the Shopify tool to fetch the shop name and the first 3 product titles. "
            "Call shopify_shop_and_products with first=3 and return a concise JSON with 'shop' and 'titles'."
        )
    })
    
    print("Agent (Shopify):", shopify_agent_result)

    # Ask the agent indirectly (do not name a tool) and let it choose the right Shopify tool
    shopify_indirect_result = await graph.ainvoke({
        "messages": (
            "Fetch the Shopify shop name and the first 2 product titles and return JSON with 'shop' and 'titles'."
        )
    })
    
    print("Agent (Shopify indirect):", shopify_indirect_result)

    # Also demonstrate a direct deterministic tool call without relying on the model
    shopify_tool = next((t for t in tools if t.name == "shopify_shop_and_products"), None)
    if shopify_tool is None:
        raise RuntimeError("shopify_shop_and_products tool not found")

    async def ainvoke_tool(tool: Any, payload: Dict[str, Any]) -> Any:
        if hasattr(tool, "ainvoke"):
            return await tool.ainvoke(payload)
        return tool.invoke(payload)

    direct_result = await ainvoke_tool(shopify_tool, {"first": 3})
    print("Direct tool call (Shopify):", direct_result)


if __name__ == "__main__":
    asyncio.run(main())




