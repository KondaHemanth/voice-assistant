import asyncio
import json
import threading
from contextlib import AsyncExitStack
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class MCPClientManager:
    def __init__(self, config_path: str = "mcp_servers.json"):
        self.config_path = config_path
        self._loop: asyncio.AbstractEventLoop | None = None
        self._thread: threading.Thread | None = None
        self._exit_stack = AsyncExitStack()
        self._sessions: dict[str, ClientSession] = {}
        self._initialized = False
        self._init_error: Exception | None = None

    def _load_config(self) -> list[dict]:
        try:
            with open(self.config_path) as f:
                data = json.load(f)
            return data.get("servers", [])
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Warning: MCP config not found or invalid ({e})")
            return []

    def start(self):
        configs = self._load_config()
        if not configs:
            print("No MCP servers configured.")
            return

        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

        future = asyncio.run_coroutine_threadsafe(
            self._initialize(configs), self._loop
        )
        try:
            future.result(timeout=30)
        except Exception as e:
            self._init_error = e
            print(f"MCP initialization error: {e}")

    def _run_loop(self):
        asyncio.set_event_loop(self._loop)
        self._loop.run_forever()

    async def _initialize(self, configs: list[dict]):
        for cfg in configs:
            name = cfg["name"]
            try:
                params = StdioServerParameters(
                    command=cfg["command"],
                    args=cfg.get("args", []),
                    env=cfg.get("env"),
                )
                transport = await self._exit_stack.enter_async_context(
                    stdio_client(params)
                )
                read, write = transport
                session = await self._exit_stack.enter_async_context(
                    ClientSession(read, write)
                )
                await session.initialize()
                self._sessions[name] = session
                print(f"MCP connected: {name}")
            except Exception as e:
                print(f"MCP failed to connect '{name}': {e}")

        self._initialized = True

    def list_tools(self) -> list[tuple[str, str, dict]]:
        if not self._loop or not self._loop.is_running():
            return []

        future = asyncio.run_coroutine_threadsafe(
            self._list_tools_async(), self._loop
        )
        return future.result(timeout=10)

    async def _list_tools_async(self) -> list[tuple[str, str, dict]]:
        results = []
        for name, session in self._sessions.items():
            try:
                tools_result = await session.list_tools()
                for tool in tools_result.tools:
                    results.append((name, tool.name, tool.inputSchema))
            except Exception as e:
                print(f"Error listing tools for '{name}': {e}")
        return results

    def call_tool(self, server_name: str, tool_name: str, arguments: dict[str, Any]) -> str:
        if not self._loop or not self._loop.is_running():
            return f"Error: MCP not connected for server '{server_name}'"

        future = asyncio.run_coroutine_threadsafe(
            self._call_tool_async(server_name, tool_name, arguments), self._loop
        )
        return future.result(timeout=60)

    async def _call_tool_async(self, server_name: str, tool_name: str, arguments: dict[str, Any]) -> str:
        session = self._sessions.get(server_name)
        if not session:
            return f"Error: Unknown MCP server '{server_name}'"

        result = await session.call_tool(tool_name, arguments)
        parts = []
        for content in result.content:
            if hasattr(content, 'text'):
                parts.append(content.text)
            else:
                parts.append(str(content))
        return "\n".join(parts)

    def cleanup(self):
        if self._loop and self._loop.is_running():
            future = asyncio.run_coroutine_threadsafe(
                self._cleanup_async(), self._loop
            )
            try:
                future.result(timeout=10)
            except Exception:
                pass
            self._loop.call_soon_threadsafe(self._loop.stop)
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)

    async def _cleanup_async(self):
        await self._exit_stack.aclose()
        self._sessions.clear()
        self._initialized = False
