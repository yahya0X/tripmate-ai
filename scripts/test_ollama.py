# TODO:
# Test communication between Python and the local Ollama model.
from langchain_ollama import ChatOllama


def main():
    print("Connecting to Ollama...")

    llm = ChatOllama(
        model="llama3.1",
        temperature=0.2
    )

    response = llm.invoke(
        "Explain what an AI agent is in two sentences."
    )

    print("\nModel response:")
    print(response.content)

    print("\n✓ Python successfully connected to Ollama!")


if __name__ == "__main__":
    main()