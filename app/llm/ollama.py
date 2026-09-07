from langchain_ollama import ChatOllama


def get_llm():
    """
    Creates and returns the local Ollama language model.
    """

    llm = ChatOllama(
        model="llama3.1",
        temperature=0.2
    )

    return llm