from app.rag.loader import load_documents


def main():
    text = load_documents()

    print("Loaded document successfully!\n")
    print(text)


if __name__ == "__main__":
    main()