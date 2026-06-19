import os

from langchain_ollama import ChatOllama

from RealtimeTTS import TextToAudioStream, KokoroEngine
from utils.tools.mcp_client import MCPClientManager
from utils.tools.registry import ToolRegistry
from utils.voice import capture_and_convert_voice_to_text


def search_tool(query: str) -> str:
    return f"Search results for '{query}'"


if __name__ == "__main__":
    engine = KokoroEngine()
    engine.set_voice("0.7*am_michael + 0.3*am_onyx")
    stream = TextToAudioStream(engine)

    mcp_client = MCPClientManager("mcp_servers.json")
    mcp_client.start()

    registry = ToolRegistry()

    # Test tool
    registry.register_local(
        "search_tool", search_tool, "Search for information on the web"
    )

    try:
        registry.register_mcp_tools(mcp_client)
    except Exception as e:
        print(f"Warning: Could not register MCP tools: {e}")

    all_tools = registry.get_all_tools()
    tool_names = registry.get_tool_names()

    ollama = ChatOllama(
        model='qwen3.5:2b',
        base_url="http://localhost:11434",
        reasoning=False,
    ).bind_tools(all_tools)

    interrupt_count = 0

    def token_stream(prompt: str):
        for chunk in ollama.stream(prompt):
            if chunk.tool_calls:
                for tc in chunk.tool_calls:
                    name = tc.get('name')
                    args = tc.get('args', {})
                    if name in tool_names:
                        result = registry.call_tool(name, **args)
                        print(f"\nTool response: {result}\n")
                        yield f" {result} "
            elif chunk.content:
                yield chunk.content

    try:
        while True:
            try:
                user_input = capture_and_convert_voice_to_text()
                if not user_input.strip():
                    continue

                print(f"User input: {user_input}")

                stream.feed(token_stream(user_input))
                stream.play()

                interrupt_count = 0

            except KeyboardInterrupt:
                interrupt_count += 1
                if interrupt_count == 1:
                    stream.stop()
                    print("\n[Voice stopped. Press Ctrl+C again to exit.]")
                else:
                    raise

    except (KeyboardInterrupt, SystemExit):
        print("\nExiting...")
        os._exit(0)
    finally:
        mcp_client.cleanup()
