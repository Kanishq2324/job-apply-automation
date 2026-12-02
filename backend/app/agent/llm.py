
from langchain_ollama import ChatOllama


def get_llm():
    return ChatOllama(
        model="qwen2.5:3b",
        temperature=0,
        base_url="http://localhost:11434",
        num_ctx=4096,
        num_predict=800,
        client_kwargs={"timeout": 120.0}
    )
