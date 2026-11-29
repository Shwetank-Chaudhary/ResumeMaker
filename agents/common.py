
from pathlib import Path
from langchain_ollama import ChatOllama


root_dir = Path(__file__).parent.parent

def ollama_llm(model:str = "qwen3:1.7b", reasoning:bool=True, temp:float = 0, verbose:bool = True):
    return ChatOllama(
        model = model,
        verbose = verbose,
        reasoning = reasoning,
        temperature = temp
    )


if __name__ == "__main__":
    model = "qwen3:1.7b"
    reasoning = True
    temp = 0.7

    llm = ollama_llm(model, reasoning, temp)
    response = llm.invoke("What is the capital of France?")
    print(response.content)