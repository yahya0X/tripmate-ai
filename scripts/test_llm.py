from app.llm.ollama import get_llm


def main():
    print("Getting LLM from centralized configuration...")

    llm = get_llm()

    print("Sending prompt to LLM...")

    response = llm.invoke(
        "You are an AI travel assistant. Say hello and tell me your role in one sentence."
    )

    print("\nLLM Response:")
    print(response.content)

    print("\n✓ Centralized LLM configuration works!")


if __name__ == "__main__":
    main()