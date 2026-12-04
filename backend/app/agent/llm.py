
from langchain_ollama import ChatOllama


def get_llm(num_predict: int = 800):
    return ChatOllama(
        model="qwen2.5:7b",
        temperature=0,
        base_url="http://localhost:11434",
        num_ctx=4096,
        num_predict=num_predict,
        client_kwargs={"timeout": 120.0}
    )
