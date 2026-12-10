"""Verify PharmaStock MCP server over both stdio and HTTP (/mcp) transports."""

import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client


async def check_session(session: ClientSession, label: str) -> None:
    await session.initialize()
    tools = await session.list_tools()
    resources = await session.list_resources()
    prompts = await session.list_prompts()

    print(f"\n=== {label} ===")
    print("Tools:", [t.name for t in tools.tools])
    print("Resources count:", len(resources.resources), "| First:", resources.resources[0].uri)
    print("Prompts:", [p.name for p in prompts.prompts])

    tool_out = await session.call_tool("check_medicine_stock", {"query": "Napa"})
    print("Tool output:", tool_out.content[0].text[:140], "...")

    res_out = await session.read_resource(resources.resources[0].uri)
    print("Resource output:", res_out.contents[0].text[:140], "...")

    prompt_out = await session.get_prompt(
        "compare_medicines", {"medicine_a": "Sergel", "medicine_b": "Maxpro"}
    )
    print("Prompt output:", prompt_out.messages[0].content.text[:140], "...")


async def main() -> None:
    # 1. Verify stdio transport
    params = StdioServerParameters(command=sys.executable, args=["-m", "app.mcp.stdio"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await check_session(session, "MCP stdio transport")

    # 2. Verify Streamable HTTP transport (/mcp)
    async with streamable_http_client("http://localhost:8002/mcp/") as (read, write):

        async with ClientSession(read, write) as session:
            await check_session(session, "MCP HTTP transport (/mcp)")


if __name__ == "__main__":
    asyncio.run(main())
