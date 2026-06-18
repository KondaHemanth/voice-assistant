from langchain_ollama import ChatOllama

from utils.voice import capture_and_convert_voice_to_text

from RealtimeTTS import TextToAudioStream, KokoroEngine

def search_tool(query: str) -> str:
    # Placeholder for a search tool implementation
    return f"Search results for '{query}'"

#? TODO: MCP connection

def get_user_input() -> str:
    return capture_and_convert_voice_to_text()

def call_llm(model):
    
    user_input = get_user_input()
    print(f"User input: {user_input}")
    
    def llm_token_stream(user_input: str):
        # print(ollama.invoke("whats the weather like in new york?"))

        for chunk in model.stream(user_input):
        # for chunk in ollama.stream("whats the weather like in new york?"):
            if chunk.tool_calls:
                tool_resp = tools[chunk.tool_calls[0].get('name')](**chunk.tool_calls[0].get('args', {}))
                print(f"\nTool response: {tool_resp}\n")
                yield f" {tool_resp} "
            elif chunk.content:
                yield chunk.content

    stream.feed(llm_token_stream(user_input))
    stream.play()

    return stream

    # stream.stop()

if __name__ == "__main__":

    # engine = KokoroEngine(voice="am_michael", default_speed=0.9)
    engine = KokoroEngine()
    engine.set_voice("0.7*am_michael + 0.3*am_onyx")
    stream = TextToAudioStream(engine)

    tools = {
        "search_tool": search_tool
    }

    ollama = ChatOllama(
        model='qwen3.5:2b',
        base_url="http://localhost:11434",
        reasoning=False,
        ).bind_tools([search_tool])
    
    try:
        while True:
            stream = call_llm(ollama)
    except KeyboardInterrupt:
        print("Exiting...")
        stream.stop() #! Fix this 
    