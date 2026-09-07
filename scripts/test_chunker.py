from app.rag.loader import load_documents
from app.rag.chunker import split_into_chunks


def main():
    text = load_documents()

    chunks = split_into_chunks(text)

    print(f"Number of chunks: {len(chunks)}\n")

    for index, chunk in enumerate(chunks, start=1):
        print(f"--- Chunk {index} ---")
        print(chunk)
        print()


if __name__ == "__main__":
    main()