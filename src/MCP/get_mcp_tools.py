import asyncio
import os
from dotenv import load_dotenv
from langchain_mcp_adapters.tools import load_mcp_tools
from mcp.client.streamable_http import streamable_http_client
from mcp import ClientSession

load_dotenv()

async def mcp_tools_example():
    url = os.getenv("MCP_SERVER_URL")

    async with streamable_http_client(url=url) as (read, write, _):
        async with ClientSession(read, write) as mcp_session:
            await mcp_session.initialize()

            tools = await load_mcp_tools(mcp_session)

            print(tools)

asyncio.run(mcp_tools_example())