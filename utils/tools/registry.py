from typing import Any, Callable

from utils.tools.mcp_client import MCPClientManager


def _make_mcp_wrapper(
    mcp_client: MCPClientManager,
    server_name: str,
    tool_name: str,
    schema: dict,
) -> Callable:
    def _call(**kwargs: Any) -> str:
        return mcp_client.call_tool(server_name, tool_name, kwargs)

    _call.__name__ = tool_name
    _call.__doc__ = schema.get("description", tool_name)
    return _call


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, Callable] = {}

    def register_local(self, name: str, fn: Callable, description: str | None = None):
        if description:
            fn.__doc__ = description
        self._tools[name] = fn

    def register_mcp_tools(self, mcp_client: MCPClientManager):
        mcp_tools = mcp_client.list_tools()
        if not mcp_tools:
            return

        for server_name, tool_name, schema in mcp_tools:
            if tool_name in self._tools:
                print(f"Warning: Tool '{tool_name}' already registered, skipping MCP version")
                continue
            wrapper = _make_mcp_wrapper(mcp_client, server_name, tool_name, schema)
            self._tools[tool_name] = wrapper
            print(f"Registered MCP tool: {tool_name} (from {server_name})")

    def get_all_tools(self) -> list[Callable]:
        return list(self._tools.values())

    def get_tool_names(self) -> list[str]:
        return list(self._tools.keys())

    def call_tool(self, name: str, **kwargs: Any) -> str:
        fn = self._tools.get(name)
        if fn is None:
            raise KeyError(f"Tool '{name}' not found")
        return fn(**kwargs)
