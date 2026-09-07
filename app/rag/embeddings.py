from sentence_transformers import SentenceTransformer


def get_embedding_model():
    """
    Creates and returns the local embedding model.
    """

    model = SentenceTransformer("all-MiniLM-L6-v2")

    return model


def create_embeddings(chunks: list[str]):
    """
    Converts text chunks into numerical vectors.
    """

    model = get_embedding_model()

    embeddings = model.encode(chunks)

    return embeddings