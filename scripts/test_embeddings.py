from app.rag.loader import load_documents
from app.rag.chunker import split_into_chunks
from app.rag.embeddings import create_embeddings


def main():
    text = load_documents()

    chunks = split_into_chunks(text)

    embeddings = create_embeddings(chunks)

    print(f"Number of chunks: {len(chunks)}")
    print(f"Number of embeddings: {len(embeddings)}")
    print(f"Embedding dimensions: {len(embeddings[0])}")

    print("\nFirst embedding:")
    print(embeddings[0])


if __name__ == "__main__":
    main()