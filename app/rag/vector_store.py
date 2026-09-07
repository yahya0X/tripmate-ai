import chromadb

from app.rag.loader import load_documents
from app.rag.chunker import split_into_chunks
from app.rag.embeddings import create_embeddings


def create_vector_store():
    """
    Creates or loads a local Chroma vector store
    containing our Rome travel knowledge.
    """

    client = chromadb.PersistentClient(
        path="data/chroma"
    )

    collection = client.get_or_create_collection(
        name="rome_travel"
    )

    # Only build the vector store if it is empty.
    if collection.count() == 0:

        text = load_documents()

        chunks = split_into_chunks(text)

        embeddings = create_embeddings(chunks)

        collection.add(
            ids=[f"chunk_{i}" for i in range(len(chunks))],
            documents=chunks,
            embeddings=embeddings.tolist(),
        )

    return collection
def search_vector_store(
    collection,
    query: str,
    number_of_results: int = 3,
    max_distance: float = 1.5,
):
    """
    Searches the vector store and returns relevant documents
    together with their distance scores.
    """

    query_embedding = create_embeddings([query])[0]

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=number_of_results,
    )

    documents = results["documents"][0]
    distances = results["distances"][0]

   
    filtered_results = []
        

    for document, distance in zip(documents, distances):
        if distance <= max_distance:
            filtered_results.append({
                "document": document,
                "distance": distance,
            })

    return filtered_results