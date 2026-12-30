"""MCP host side: connect to several MCP servers over stdio and call their tools."""
import json
import sys
from contextlib import AsyncExitStack

from mcp.client.client import Client
from mcp.client.stdio import StdioServerParameters

SERVERS = {
    "rnd": "contoso_agents.mcp_servers.rnd_server",
    "finance": "contoso_agents.mcp_servers.finance_server",
}


class MCPHub:
    """Holds one MCP client per server and routes tool calls by server name."""

    def __init__(self) -> None:
        self._stack = AsyncExitStack()
        self.clients: dict[str, Client] = {}

    async def __aenter__(self) -> "MCPHub":
        for name, module in SERVERS.items():
            params = StdioServerParameters(command=sys.executable, args=["-m", module])
            self.clients[name] = await self._stack.enter_async_context(Client(params))
        return self

    async def __aexit__(self, *exc) -> None:
        await self._stack.aclose()

    async def tools(self) -> dict[str, list[str]]:
        return {name: [t.name for t in (await c.list_tools()).tools] for name, c in self.clients.items()}

    async def call(self, server: str, tool: str, **arguments):
        result = await self.clients[server].call_tool(tool, arguments)
        if result.is_error:
            raise RuntimeError(result.content[0].text)
        if result.structured_content is not None:
            data = result.structured_content
            return data.get("result", data) if isinstance(data, dict) else data
        return json.loads(result.content[0].text)
